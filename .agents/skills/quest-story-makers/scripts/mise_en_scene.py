#!/usr/bin/env python3
"""Compiler une scène en conduite JSON et en pistes de caméra pour quatre moteurs."""
import argparse
import json
import math
from pathlib import Path
import sys
from dialogues import Conversation, charger, SOURCE
from parcours import champs, liste, texte, verifier

REGIE = SOURCE.with_name("regie.json")
MOTEURS = ("three", "godot", "unity", "unreal")


def nombre(v):
    return type(v) in (float,int) and math.isfinite(v)


def _vecteur(v):
    return isinstance(v,list) and len(v)==3 and all(nombre(k) and abs(k)<=1e5 for k in v)


def _viser(a,b,c):
    # La verticale du regard ne doit pas coïncider avec la verticale du monde.
    x,z = a[0]-c[0], a[2]-c[2]
    dx,dz = b[0]-a[0], b[2]-a[2]
    t = -(x*dx+z*dz)/(dx*dx+dz*dz) if dx or dz else 0
    t = min(1,max(0,t))
    verifier(math.hypot(x+t*dx,z+t*dz)>0.01, "Regard indéterminé sur le trajet de caméra")


def valider(r,d):
    champs(r,"version points secours scenes","régie")
    verifier(r.get("version")==d["version"],"Versions dialogue et régie différentes")
    for cle in ("points","secours","scenes"):
        verifier(isinstance(r.get(cle),dict) and r[cle], "Table de régie manquante — "+cle)
    pts=r["points"]
    verifier(all(texte(k) and _vecteur(v) for k,v in pts.items()),"Position de scène invalide")
    verifier(set(r["secours"])==set(d["voix"]), "Prévoir un plan de repli par voix")
    for acteur,prop in r["secours"].items():
        verifier(acteur in pts and texte(prop) and prop in pts and prop not in d["voix"],
                 "Le plan de repli doit viser un décor présent")
    for nom,s in r["scenes"].items():
        champs(s,"ambiance lumiere raccord plans",nom)
        verifier(all(texte(s.get(k)) for k in ("ambiance","lumiere","raccord")),nom+" — raccord incomplet")
        verifier(nom in d["scenes"] and len(liste(s,"plans",nom))==len(d["scenes"][nom]["lignes"]),
                 nom+" — synchroniser les plans et les répliques")
        for p in s["plans"]:
            champs(p,"duree dep fin cible champ visage geste regard",nom)
            verifier(all(texte(p.get(k)) for k in ("visage","geste","regard","cible"))
                     and p["cible"] in pts and p["regard"] in pts,nom+" — intention ou point absent")
            verifier(_vecteur(p.get("dep")) and _vecteur(p.get("fin")),nom+" — cadrage invalide")
            verifier(nombre(p.get("duree")) and 0.1<=p["duree"]<=600
                     and nombre(p.get("champ")) and 5<=p["champ"]<=130, nom+" — durée ou angle invalide")
            for cible in {p["cible"],r["secours"].get(p["cible"],p["cible"])}:
                _viser(p["dep"],p["fin"],pts[cible])


def conduite(scene, r=None, d=None, hors_champ=(), contexte=None):
    """Coordonnées en mètres dans le repère du décor, Y vers le haut et -Z vers l'avant."""
    r=charger(REGIE) if r is None else r
    c=Conversation(d)
    valider(r,c.d)
    verifier(texte(scene) and scene in r["scenes"], "Scène sans découpage")
    verifier(set(hors_champ)<=c.d["voix"].keys(), "Personne hors champ inconnue")
    if contexte is not None:
        champs(contexte,"ajoute retire absents liens","contexte")
        c.agir(dict(op="contexte",**contexte))
    masques=set(hors_champ)|c.absents
    s=r["scenes"][scene]
    c.agir(dict(op="ouvrir",scene=scene))
    piste=[]
    while c.lire():
        n=c.pile[-1]["n"]
        p=s["plans"][n]
        instant=piste[-1]["fin"] if piste else 0.
        cible,regard=p["cible"],p["regard"]
        if cible in masques:
            cible=r["secours"][cible]
        if regard in masques:
            regard=r["secours"][regard]
        ligne=c.lire()
        visible=ligne["voix"] not in masques
        piste.append(dict(id=scene+"-"+str(n+1), debut=instant, fin=round(instant+p["duree"],6),
                          origine=p["dep"], arrivee=p["fin"], cible=r["points"][cible],
                          vise=cible, champ_vertical=p["champ"], replique=ligne,
                          jeu=dict(visible=visible, regard=r["points"][regard] if visible else None,
                                   visage=p["visage"] if visible else None, geste=p["geste"] if visible else None)))
        c.agir(dict(op="entendu"))
    verifier(piste,"Aucune réplique éligible. Garder la caméra de jeu.")
    return dict(scene=scene,version=r["version"],plans=piste,duree=piste[-1]["fin"],
                ambiance=s["ambiance"],lumiere=s["lumiere"],raccord=s["raccord"])


def convertir(v,moteur):
    x,y,z=v
    if moteur=="unreal":
        return [-100*z,100*x,100*y]
    if moteur=="unity":
        return [x,y,-z]
    verifier(moteur in ("three","godot"),"Cible d'export inconnue")
    return [x,y,z]


def piste(c,moteur,ratio=16/9):
    verifier(nombre(ratio) and 0.1<=ratio<=8,"Rapport largeur/hauteur invalide")
    sortie=[]
    for p in c["plans"]:
        angle=p["champ_vertical"]
        if moteur=="unreal":
            angle=math.degrees(2*math.atan(math.tan(math.radians(angle)/2)*ratio))
        sortie.append([p["debut"],p["fin"],*(convertir(p[k],moteur) for k in ("origine","arrivee","cible")),angle])
    return sortie


def echantillon(lignes,instant):
    """Retourner le plan actif, ou None hors séquence. Intervalles fermés à gauche."""
    verifier(nombre(instant),"Temps invalide")
    for i,(debut,fin,a,b,cible,angle) in enumerate(lignes):
        if debut<=instant<fin:
            t=(instant-debut)/(fin-debut)
            w=t*t*(3-2*t)
            return dict(index=i,position=[(1-w)*x+w*y for x,y in zip(a,b)],cible=cible,angle=angle)
    return None


THREE = """// La caméra perspective doit être dans le repère racine, sans parent transformé.
const shots = __PLAN__;
export function applyShot(camera, seconds, origin=[0,0,0]) {
  const i = shots.findIndex(([a,b]) => a <= seconds && seconds < b);
  if (i < 0) return -1;
  const [a,b,start,end,focus,degrees] = shots[i];
  const t = (seconds-a)/(b-a), w = t*t*(3-2*t);
  camera.position.set(...start.map((v,k) => origin[k]+v+(end[k]-v)*w));
  camera.lookAt(...focus.map((v,k) => origin[k]+v));
  camera.fov = degrees;
  camera.updateProjectionMatrix();
  return i;
}
"""

GODOT = """extends RefCounted

const SHOTS = __PLAN__

static func apply_shot(camera: Camera3D, seconds: float, origin: Vector3 = Vector3.ZERO) -> int:
    for i in range(SHOTS.size()):
        var s: Array = SHOTS[i]
        if seconds >= s[0] and seconds < s[1]:
            var t: float = (seconds-s[0])/(s[1]-s[0])
            var a := Vector3(s[2][0], s[2][1], s[2][2])
            var b := Vector3(s[3][0], s[3][1], s[3][2])
            var target := Vector3(s[4][0], s[4][1], s[4][2])
            camera.keep_aspect = Camera3D.KEEP_HEIGHT
            camera.fov = s[5]
            camera.look_at_from_position(origin+a.lerp(b, t*t*(3.0-2.0*t)), origin+target, Vector3.UP)
            return i
    return -1
"""

UNITY = """using UnityEngine;

public static class QsmShots {
    public static int Apply(Camera camera, float seconds, Vector3 origin) {
__PLAN__
        return -1;
    }
}
"""

UNREAL = """#pragma once
#include "CoreMinimal.h"
#include "Camera/CameraComponent.h"

namespace QsmShots {
    inline int32 Apply(UCameraComponent& Camera, float Seconds, const FVector& Origin) {
__PLAN__
        return -1;
    }
}
"""


def _bloc(i,s,cpp):
    def f(n):
        return str(round(float(n),8))+"f"
    def vec(v):
        return ("FVector(" if cpp else "new Vector3(")+", ".join(map(f,v))+")"
    a,b,start,end,target,angle=s
    temps="Seconds" if cpp else "seconds"
    corps=[f"if ({temps} >= {f(a)} && {temps} < {f(b)}) "+"{",
           f"    float u = ({temps}-{f(a)})/({f(b)}-{f(a)});",
           "    float w = u*u*(3.0f-2.0f*u);"]
    if cpp:
        corps += [f"    const FVector P = Origin + FMath::Lerp({vec(start)}, {vec(end)}, w);",
                  f"    Camera.SetWorldLocationAndRotation(P, (Origin + {vec(target)} - P).Rotation());",
                  f"    Camera.SetFieldOfView({f(angle)});"]
    else:
        corps += [f"    camera.transform.position = origin + Vector3.Lerp({vec(start)}, {vec(end)}, w);",
                  f"    camera.transform.LookAt(origin + {vec(target)}, Vector3.up);",
                  f"    camera.fieldOfView = {f(angle)};"]
    corps += [f"    return {i};","}"]
    return "\n".join("        "+l for l in corps)


def exporter(c,moteur,ratio=16/9):
    if moteur=="json":
        return json.dumps(c,ensure_ascii=False,indent=2)+"\n"
    lignes=piste(c,moteur,ratio)
    if moteur in ("three","godot"):
        bloc=json.dumps(lignes,allow_nan=False)
    else:
        bloc="\n".join(_bloc(i,s,moteur=="unreal") for i,s in enumerate(lignes))
    return {"unity":UNITY,"unreal":UNREAL,"three":THREE,"godot":GODOT}[moteur].replace("__PLAN__",bloc)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("scene")
    p.add_argument("--regie",type=Path,default=REGIE)
    p.add_argument("--dialogues",type=Path,default=SOURCE)
    p.add_argument("--cible",choices=("json",)+MOTEURS,default="json")
    p.add_argument("--hors-champ",action="append",default=[])
    p.add_argument("--absent",action="append",default=[])
    p.add_argument("--fait",action="append",default=[])
    p.add_argument("--ratio",type=float,default=16/9)
    p.add_argument("--sortie",type=Path)
    opt=p.parse_args()
    try:
        c=conduite(opt.scene,charger(opt.regie),charger(opt.dialogues),opt.hors_champ,
                   dict(ajoute=opt.fait,absents=opt.absent))
        contenu=exporter(c,opt.cible,opt.ratio)
        if opt.sortie:
            with opt.sortie.open("x",encoding="utf-8",newline="\n") as f:
                f.write(contenu)
        else:
            print(contenu,end="")
    except (ValueError,OSError) as exc:
        print(exc,file=sys.stderr)
        sys.exit(2)
