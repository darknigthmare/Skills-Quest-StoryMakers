"""Vérifier la liaison centrale, les garde-fous et la lecture du corpus, sans réseau."""
from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / ".agents/skills/quest-story-makers"
DIST = ROOT / "distribution/quest-story-makers"
sys.path[:0] = [str(ROOT), str(SKILL / "scripts"), str(DIST)]
import install
import resolve
import corpus


class Relais(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name).resolve()
        self.log = redirect_stdout(StringIO())
        self.log.__enter__()
        self.addCleanup(self.log.__exit__, None, None, None)

    def test_previsualisation_sans_ecriture(self):
        install.installer(self.base, simulation=True)
        self.assertEqual(list(self.base.iterdir()), [])

    def test_deux_relais_sans_copie_du_guide(self):
        install.installer(self.base)
        install.installer(self.base)
        for cible, modifications in install.preparer(self.base):
            self.assertFalse(modifications)
            self.assertEqual({p.name for p in cible.iterdir()}, {"SKILL.md", "resolve.py"})
            self.assertIn(resolve.HEAD, (cible / "SKILL.md").read_text("utf-8"))

    def test_conflit_verifie_avant_ecriture(self):
        cible = self.base / ".claude/skills/quest-story-makers"
        cible.mkdir(parents=True)
        f = cible / "SKILL.md"
        f.write_text("local", encoding="utf-8")
        with self.assertRaises(ValueError):
            install.installer(self.base)
        self.assertEqual(f.read_text(encoding="utf-8"), "local")
        self.assertFalse((self.base / ".agents").exists())

    def test_un_seul_agent(self):
        install.installer(self.base, agent="codex")
        self.assertFalse((self.base / ".claude").exists())

    def test_deux_versions_sans_reinstallation(self):
        install.installer(self.base)
        versions = iter(["a" * 40, "b" * 40])
        appels = []

        def github(url):
            appels.append(url)
            if url == resolve.HEAD:
                return json.dumps({"sha": next(versions)})
            if url.endswith("/SKILL.md"):
                return (SKILL / "SKILL.md").read_text("utf-8")
            return "document"

        ancien, _ = resolve.resoudre(get=github)
        nouveau, _ = resolve.resoudre(get=github)
        lecture, _ = resolve.resoudre("references/corpus.md", ancien, github)
        self.assertNotEqual(ancien, nouveau)
        self.assertEqual(ancien, lecture)
        self.assertEqual(appels.count(resolve.HEAD), 2)
        self.assertEqual(appels[-1], resolve.RAW + ancien + "/" + resolve.BASE + "references/corpus.md")
        self.assertTrue(all(not changements for _, changements in install.preparer(self.base)))

    def test_refuse_version_ou_chemin_invalide(self):
        for kwargs in ({"rev": "main"}, {"rev": ""}, {"chemin": "../secret"},
                       {"chemin": "https://example.org"}, {"chemin": "references/../secret.md"}):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                resolve.resoudre(get=lambda url: self.fail(url), **kwargs)

    def test_ressource_absente_ou_invalide(self):
        for reponse in ["", "<html>404", "autre document"]:
            with self.subTest(reponse=reponse), self.assertRaises(ValueError):
                resolve.resoudre(rev="0" * 40, get=lambda url: reponse)
        with self.assertRaises(OSError):
            resolve.resoudre(get=lambda url: (_ for _ in ()).throw(OSError("offline")))

    def test_guide_relais_et_entrees_concordent(self):
        entetes = {(f / "SKILL.md").read_text("utf-8").split("---")[1]
                   for f in (SKILL, DIST, ROOT / ".claude/skills/quest-story-makers")}
        self.assertEqual(len(entetes), 1)
        self.assertIn(resolve.REPO, resolve.HEAD)
        self.assertEqual((ROOT / resolve.BASE).resolve(), SKILL.resolve())


class Corpus(unittest.TestCase):
    def test_exemples_et_sources(self):
        cas = corpus.lire()
        self.assertGreaterEqual(len(cas), 50)
        self.assertGreaterEqual(len({c["jeu"] for c in cas}), 35)
        self.assertEqual(len(cas), len({(c["jeu"], c["titre"]) for c in cas}))
        self.assertTrue(all(c["sources"] and c["actions"] != c["analyse"] for c in cas))

    def test_fedex_traverse_plusieurs_statuts(self):
        tous = corpus.lire()
        self.assertGreaterEqual(len(corpus.filtrer(tous, tags=["FEDEX"])), 16)
        for statut in ("principale", "secondaire", "journaliere"):
            self.assertTrue(corpus.filtrer(tous, statut=statut, tags=["fedex"]))

    def test_comptage_utile_et_contraste(self):
        resultat = corpus.filtrer(corpus.lire(), tags=["deduction", "comptage"])
        self.assertIn("M46", [c["id"] for c in resultat])
        self.assertEqual(len(corpus.filtrer(corpus.lire(), ids=["M03", "m11", "M24"])), 3)


if __name__ == "__main__":
    unittest.main()
