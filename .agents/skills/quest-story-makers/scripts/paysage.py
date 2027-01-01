"""Décor vectoriel original du funiculaire. Les rails et les cabines partagent la même pente."""
from random import Random


def panorama():
    rng=Random(81)
    def pins(teinte,base,rayon,mini,maxi,n):
        out=[]
        for i in range(n):
            x=rng.randint(-10,1250)
            y=round(base+.15*x+rng.randint(-rayon,rayon))
            h=rng.randint(mini,maxi)
            out.append(f'<use href="#pin" transform="translate({x} {y}) scale({h/60:.2f})"/>')
        return '<g fill="'+teinte+'">'+''.join(out)+'</g>'
    def immeuble(x,y,w,h):
        teinte=rng.choice(["#3c5664","#304b57","#466671","#243f4d"])
        bloc=f'<path fill="{teinte}" d="M{x} {y}v-{h}h{w}v{h}Z"/>'
        for i in range(x+3,x+w-2,6):
            for j in range(y-h+4,y-4,9):
                if rng.random()<.54:
                    bloc+=f'<rect x="{i}" y="{j}" width="3" height="4" fill="#ffda90" opacity="{rng.choice([.4,.7,1])}"/>'
        return bloc
    maisons="".join(immeuble(x,347+rng.randint(-3,6),rng.randint(12,21),rng.randint(21,62))
                    for x in range(802,1240,17))
    detail="".join(f'<path d="M{x} 0v12h30l-30 -12M{x} 12l30 -12"/>' for x in range(110,1100,30))
    flocons="".join(f'<circle cx="{rng.randint(0,1240)}" cy="{rng.randint(0,375)}" r="{rng.choice([.65,.85,1.3,1.8])}"/>'
                     for _ in range(138))
    return r"""<svg id="vallee" viewBox="0 0 1240 376" xmlns="http://www.w3.org/2000/svg" role="img"
 aria-label="Contrepoids, funiculaire des Hautes-Serres. Les cabines orange et bleue se font contrepoids.">
<defs>
 <linearGradient id="ciel" x2="0" y2="1"><stop stop-color="#285269"/><stop offset=".48" stop-color="#f2ae83"/><stop offset=".9" stop-color="#fce1a7"/></linearGradient>
 <linearGradient id="neige" x2=".28" y2="1"><stop stop-color="#fff3db"/><stop offset="1" stop-color="#96b6c4"/></linearGradient>
 <linearGradient id="brume" x2="0" y2="1"><stop stop-color="#fff5ce" stop-opacity="0"/><stop offset="1" stop-color="#ffdfaa" stop-opacity=".58"/></linearGradient>
 <radialGradient id="halo"><stop stop-color="#ffebba" stop-opacity=".88"/><stop offset="1" stop-color="#ffbf90" stop-opacity="0"/></radialGradient>
 <path id="pin" d="M-1 0v-7l-13 2 9 -15 -7 2 8 -14 -5 1 7 -14 -4 1 6 -16 6 16 -4 -1 7 14 -5 -1 8 14 -7 -2 9 15 -13 -2v7Z"/>
 <g id="cab">
  <g stroke="#122d3b" stroke-width="2.5"><path d="M-42 -16h85v10h-85Z" fill="#102d3a"/>
  <circle cx="-28" cy="-4" r="6" fill="#587280"/><circle cx="27" cy="-4" r="6" fill="#587280"/>
  <path d="M-42 -45l7 -6h63l15 11v26h-86Z" fill="currentColor"/>
  <path d="M-42 -46l8 -6h64l10 8h-82Z" fill="#ffefd7"/>
  <path d="M-40 -41h72l8 6v10h-80Z" fill="#132f40"/></g>
  <path d="M-33 -38h7l-6 10h-6ZM-8 -38h11l-6 10h-11ZM20 -38h6l-7 10h-6Z" fill="#a2c9cb" opacity=".8"/>
  <path d="M-21 -42v17m16 -17v17m16 -17v17m16 -17v17" stroke="currentColor" stroke-width="3"/>
  <path d="M-41 -20h81" stroke="#fff2d6" stroke-width="2.5"/><path d="M34 -22h6v4h-6Z" fill="#fff3ac"/>
  <path d="M-8 -52v-7h19v7" stroke="#182f37" stroke-width="2" fill="#355864"/>
 </g>
</defs>
<path d="M0 0h1240v376H0Z" fill="url(#ciel)"/>
<circle cx="823" cy="111" r="212" fill="url(#halo)"/><circle cx="823" cy="111" r="49" fill="#fff5cb"/>
<path d="M0 40l90 -5 109 11 123 -2 -67 6H0ZM669 84l80 -7 115 10 101 2 -79 4 -209 -4ZM858 39l135 9 154 -4 -183 11Z" fill="#ffdec0" opacity=".47"/>
<path d="M0 134L152 58l46 17 95 -58 95 92L551 16l82 105L732 69l99 83 92 -28 108 -84 115 83 94 -65v276H0Z" fill="#79919d"/>
<path d="M173 82l120 -65 -12 23 25 -2 10 22 17 -2 27 41 -65 -43 -21 19 -2 -15ZM391 109L551 16l-20 27 -40 18 2 12 -52 14 -9 14ZM551 16l82 105 -52 -46 -11 4 -17 -28 -34 11ZM683 98l49 -29 34 29 -41 -15 -5 10ZM936 116l95 -76 -4 34 -30 20 -4 -11ZM1031 40l115 83 -54 -21 -34 -29 -14 5Z" fill="#f3d9c4"/>
<path d="M0 220l109 -107 71 26 42 17 164 -119 42 28 31 44 31 11 65 54 62 -22 60 -34 138 64 102 -42 62 -39 80 -19 40 -32 141 98v210H0Z" fill="#445f74"/>
<path d="M222 156L386 37l-65 72 -9 -6 -32 41 2 -18ZM386 37l42 28 31 44 31 11 65 54 -101 -47 -20 -6 -36 -43 -15 12 6 -26 -37 36ZM531 166l146 -48 -30 26 -52 10 -31 17ZM677 118l82 39 -44 -7 -27 -16 -37 4Z" fill="url(#neige)"/>
<path d="M915 141l64 -40 80 -19 40 -32 -12 36 -29 8 -50 12 -27 22 3 -12ZM1099 50l141 98 -102 -41 -6 -15 -16 1Z" fill="#fddeb9"/>
<path d="M0 224h1240v126H0Z" fill="#578298"/><path d="M0 66h1240v225H0Z" fill="url(#brume)"/>
<path d="M0 125l190 -46 101 65 128 29 209 84H0ZM756 218l141 -44 90 -54 49 17 99 -51 105 -18v172Z" fill="#406476"/>
<path d="M0 161l122 -42 96 37 83 28 203 48 131 68H0ZM834 272l114 -75 67 -18 98 -45 127 -10v133Z" fill="#2c5366"/>
<path d="M526 258h308m-293 8h250m-177 12h177m-64 -13h155m-242 -28h206m-121 7h178" stroke="#f4d8b8" stroke-width="2" opacity=".46"/>
""" +pins('#234557',157,17,18,55,195)+r"""
<path d="M0 106l112 11 83 66 138 43 65 52 193 98H0ZM638 376l149 -79 82 -55 154 -8 75 -44 142 -35v221Z" fill="#193949"/>
<path d="M0 106l112 11 83 66 138 43 65 52 193 98 -143 -42 -53 -26 -26 -1 -48 -48 -90 -27 -69 -37 -50 -38L0 140ZM660 376l127 -79 82 -55 154 -8 75 -44 142 -35v43l-112 41 -168 34 -137 19Z" fill="#c2d6d5"/>
"""+maisons+pins('#173442',235,30,18,82,125)+r"""
<path d="M271 205L573 376h408L1169 258" fill="none" stroke="#f3ce88" stroke-width="2" opacity=".27"/>
<g fill="#203843" stroke="#132f3d" stroke-width="2">
 <path d="M351 172h20l15 190h-50ZM548 201h22l20 175h-56ZM755 239h23l12 137h-48ZM949 270h24l10 106h-43Z"/>
</g>
<g stroke="#61818b" stroke-width="3" fill="none"><path d="M360 195l-9 135m203 -113l-10 153m217 -114l-9 117m203 -92l-7 86"/></g>
<g transform="translate(0 101) rotate(10)">
 <path d="M60 1h1130" stroke="#0f2938" stroke-width="6"/><path d="M63 -2h1125" stroke="#d7e5df" stroke-width="2"/>
 <g stroke="#153441" stroke-width="2.5" fill="none">"""+detail+r"""</g>
 <path d="M110 13h1018" stroke="#112c37" stroke-width="4"/>
 <path id="voieB" d="M408 0 Q476 0 503 -21 L706 -21Q738 0 828 0" fill="none" stroke="#173651" stroke-width="9"/>
 <path d="M408 0 Q476 0 503 -21 L706 -21Q738 0 828 0" fill="none" stroke="#e2ece4" stroke-width="2"/>
 <path id="voieS" d="M306 0Q365 1 426 47H800Q853 0 946 0" fill="none" stroke="#0d3641" stroke-width="10" opacity=".2"/>
 <path id="voieT" d="M306 0Q365 1 426 47H800Q853 0 946 0" fill="none" stroke="#ffd476" stroke-dasharray="9 6" stroke-width="3" opacity=".2"/>
 <path id="aiguille" d="M487 -9 L464 -7 L475 7" fill="none" stroke="#ffd89b" stroke-width="4" stroke-linecap="round"/>
</g>
<g id="haut"><path d="M0 86L55 52l52 24v54L0 116Z" fill="#192f39"/>
<path d="M0 86L55 52l62 28M0 91L70 60" fill="none" stroke="#e0e5d7" stroke-width="6"/>
<path d="M12 92h80v16H12Z" fill="#ffcc75"/><path d="M32 89v23m21 -23v23m21 -23v23" stroke="#142936" stroke-width="4"/></g>
<g transform="translate(1135 235)"><path d="M0 86V20L41 0l82 32v72Z" fill="#102b37"/><path d="M-8 22L41 0l82 32" stroke="#e6e9df" fill="none" stroke-width="7"/><path d="M10 28h89v29H10Z" fill="#eaa356"/><path d="M26 26v33m20 -33v33m20 -33v33m20 -33v33" stroke="#163744" stroke-width="6"/></g>
<path d="M0 284l97 -21 140 113H0M1240 319l-182 57h182Z" fill="#102937"/>
<g fill="#0c2532"><use href="#pin" transform="translate(94 365) scale(2.4)"/><use href="#pin" transform="translate(184 395) scale(2.4)"/><use href="#pin" transform="translate(24 344) scale(3.1)"/><use href="#pin" transform="translate(1170 403) scale(1.7)"/></g>
<g id="fret" transform="translate(1080 291) rotate(10)" color="#459ad0"><use href="#cab"/><rect x="-20" y="-3" width="40" height="6" rx="3" fill="#30687c"/><rect id="cuve" x="-20" y="-3" width="40" height="6" rx="3" fill="#6df2ed"/></g>
<g id="rouge" transform="translate(153 128) rotate(10)" color="#f26438"><use href="#cab"/><path d="M-33 -16h12" stroke="#f9bf79" stroke-width="2"/></g>
<g font-family="system-ui,sans-serif" font-weight="700" font-size="12" letter-spacing="2">
 <g transform="translate(30 20)"><rect width="179" height="27" rx="3" fill="#0c2635" opacity=".91"/><text x="12" y="18" fill="#f5f1db">HAUTES-SERRES</text></g>
 <g transform="translate(1101 188)"><rect width="108" height="27" rx="3" fill="#0c2635" opacity=".91"/><text x="13" y="18" fill="#f5f1db">LES QUAIS</text></g>
 <g transform="translate(540 292)"><rect width="152" height="27" rx="3" fill="#0c2635" opacity=".94"/><circle id="feu" cx="16" cy="13" r="5" fill="#ff855b"/><text x="29" y="18" fill="#f5f1db">CROISEMENT</text></g>
</g>
<g opacity=".6" fill="#fff">"""+flocons+"""</g></svg>"""
