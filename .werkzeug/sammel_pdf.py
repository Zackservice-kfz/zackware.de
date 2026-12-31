# Baut die Sammel-HTML für pdf/Alle_Apps_ZackWare.pdf aus apps.json und den App-Seiten.
# Aufruf im Hauptordner: python3 .werkzeug/sammel_pdf.py  -> sammel.html, dann im Browser/Chrome als PDF drucken (A4, Hintergründe an).
import json,re,html,os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'
A=json.load(open(R+'.werkzeug/apps.json'));AA={a['slug']:a for a in A}
src=open(R+'.werkzeug/rebuild.py').read()
ns={};exec(src[src.index('WORLDS = ['):src.index('WORLD_OF =')],ns);WORLDS=ns['WORLDS']
ORDER=[s for w in WORLDS for s in w[7]];WOF={s:w for w in WORLDS for s in w[7]}
# Titelseite: kleine Bereiche (bis 4 Apps) paarweise nebeneinander anordnen
CW=list(WORLDS);i=0
while i<len(CW):
    if len(CW[i][7])<=4 and (i+1>=len(CW) or len(CW[i+1][7])>4):
        j=next((k for k in range(i+2,len(CW)) if len(CW[k][7])<=4),None)
        if j is not None: CW.insert(i+1,CW.pop(j))
    i+=2 if len(CW[i][7])<=4 and i+1<len(CW) and len(CW[i+1][7])<=4 else 1
# Läufe kleiner Bereiche: bei ungerader Anzahl die ersten drei als Drittel in eine Reihe
TH=set();i=0
while i<len(CW):
    j=i
    while j<len(CW) and len(CW[j][7])<=4: j+=1
    if j-i>=3 and (j-i)%2: TH.update(w[0] for w in CW[i:i+3])
    i=max(j,i+1)
e=lambda x:html.escape(str(x))
def info(s):
    t=open(R+f'apps/{s}.html').read()
    ul=re.search(r'<ul class="bl">(.*?)</ul>',t,re.S).group(1)
    bl=[re.sub('<[^>]+>','',x) for x in re.findall(r'<span>(.*?)</span></li>',ul)][:6]
    fo=re.search(r'<p class="for"><b>Für:</b>(.*?)(?: · Infos.*?)?</p>',t,re.S)
    lead=re.search(r'<p class="lead">(.*?)</p>',t,re.S).group(1)
    return bl,(re.sub('<[^>]+>','',fo.group(1)).strip() if fo else ''),re.sub('<[^>]+>','',lead)
img=lambda p:'file://'+R+'img/'+p
pages=[]
# page numbers
pairs=[ORDER[i:i+2] for i in range(0,len(ORDER),2)]
pno={}
for n,pr in enumerate(pairs):
    for s in pr:pno[s]=n+3
cover=f'''<section class="pg cover"><div class="kick">SOFTWARE AUS OSTFRIESLAND</div><h1>Weniger Büro.<br><em>Mehr Feierabend.</em></h1>
<p class="lead">{len(ORDER)} Apps, die deine Arbeit kennen: Handwerk, Werkstatt, Hausmeister, Handel, Vertrieb, Kanzlei, Betreuung, Sachverständige, Qualitätsmanagement und Prüfer, Vermietung, Ferienwohnung, Camping, Pflege zu Hause, Sanierung und Förderung, Hof und Stall, Pferd, Hunde- und Katzenzucht, Jagd, Imkerei, Vereine, Feuerwehr, Content Creator – und IT.</p>
<div class="wl">{''.join(f'<div class="wg{(' third' if w[0] in TH else ' half') if len(w[7]) <= 4 else ''}{' q' if len(w[7]) == 4 else ''}" style="--wc:{w[4]}"><h4>{e(w[1])}</h4><div class="ic"{' style="grid-template-columns:repeat(%d,1fr)"' % len(w[7]) if 6 < len(w[7]) <= 9 else ''}>'+''.join(f'<div><img src="{img(s+"-icon.png")}"><b>{e(AA[s]["name"])}</b><small>{e(AA[s]["tagline"])}</small></div>' for s in w[7])+'</div></div>' for w in CW)}</div>
<div class="ticks"><span>✓ Kein Abo</span><span>✓ Läuft ohne Internet</span><span>✓ Daten bleiben bei dir</span><span>✓ PC · Tablet · Handy</span></div>
<div class="cf"><div><h2>Einmal kaufen.<br><em>Für immer nutzen.</em></h2><p>Ab 149 € – einmalig, ohne Abo.</p></div><div class="ct"><b>Michael Gieser · Osteel</b><br>WhatsApp @zacksoftware<br>service@zackware.de<br>zackware.de</div></div></section>'''
pages.append(cover)
idx=''.join(f'<div class="ix"><img src="{img(s+"-icon.png")}"><span><b>{e(AA[s]["name"])}</b><small>{e(AA[s]["tagline"])}</small></span><em>S. {pno[s]}</em></div>' for s in ORDER)
p2=f'''<section class="pg"><div class="kick">WARUM DIESE APPS</div><div class="me"><h2>Gebaut von einem,<br><em>der selbst geschraubt hat.</em></h2><p>Moin, ich bin Michael Gieser aus Osteel. Gelernter Kfz-Mechaniker, 10 Jahre selbstständig mit eigener Computer-Reparatur – heute baue ich Software. Ich weiß, wie es ist, wenn abends noch der Papierkram wartet. Darum sind meine Apps so gemacht, wie man wirklich arbeitet: klar, schnell und ohne Schnickschnack.</p></div>
<h3>Das haben alle Apps gemeinsam</h3><div class="feats"><div><b>Kein Abo</b>Einmal zahlen, dauerhaft nutzen. Keine monatlichen Kosten.</div><div><b>Läuft offline</b>Auch im Funkloch, im Keller oder im Stall.</div><div><b>Daten bleiben bei dir</b>Keine Cloud, kein fremder Server.</div><div><b>Windows-Programm</b>Als echtes Programm – speichert alles von selbst.</div><div><b>PC, Tablet und Handy</b>Im Browser starten oder als App aufs Handy.</div><div><b>Persönlich erreichbar</b>Kein Callcenter – du sprichst mit dem Entwickler.</div></div>
<h3>Welche App passt zu dir?</h3><div class="ixg">{idx}</div><div class="pf">© 2026 Michael Gieser – Osteel<span>2</span></div></section>'''
pages.append(p2)
for n,pr in enumerate(pairs):
    blocks=''
    for s in pr:
        a=AA[s];w=WOF[s];bl,fo,lead=info(s)
        blocks+=f'''<div class="app" style="--wc:{w[4]};--ac:{a["color"]}"><div class="wl2">{e(w[1])}</div><div class="ah"><img src="{img(s+"-icon.png")}"><div><h2>{e(a["name"])}</h2><span>{e(a["tagline"])}</span></div><div class="pr"><b>{e(a["price"])}</b><small>einmalig · kein Abo</small></div></div>
<p class="ld">{e(lead)}</p><div class="body"><img class="shot" src="{img(a["shot"])}"><ul>{"".join(f"<li>{e(x)}</li>" for x in bl)}</ul></div>{f'<p class="for"><b>Für:</b> {e(fo)}</p>' if fo else ''}<p class="web">{"Flyer und Anleitung" if s in ("zackgast-pro","zackpyro","zackgrundriss","zackgrundriss-pro") else "Demo, Flyer und Anleitung"}: <b>zackware.de/apps/{s}.html</b></p></div>'''
    pages.append(f'<section class="pg"><div class="kick">DIE APPS · {" & ".join(dict.fromkeys(WOF[s][1].upper() for s in pr))}</div>{blocks}<div class="pf">© 2026 Michael Gieser – Osteel<span>{n+3}</span></div></section>')
plist=''.join(f'<div class="pg2"><h4 style="color:{w[4]}">{e(w[1])}</h4>'+''.join(f'<div class="pl"><span><b>{e(AA[s]["name"])}</b><small>{e(AA[s]["tagline"])}</small></span><em>{e(AA[s]["price"])}</em></div>' for s in w[7])+'</div>' for w in WORLDS)
last=f'''<section class="pg"><div class="kick">PREISE & KONTAKT</div><h2>Einmal kaufen. <em>Für immer nutzen.</em></h2><div class="lc"><div><h3>Alle Preise auf einen Blick</h3><p class="sm">Einmalig, inkl. Anleitung und Windows-Programm (ZackGast: Browser und Handy) – kein Abo, keine monatlichen Kosten.</p>{plist}</div>
<div><h3>So einfach geht's</h3><div class="st"><i>1</i><div><b>Melden</b>WhatsApp oder E-Mail – sag kurz, was du machst.</div></div><div class="st"><i>2</i><div><b>Demo testen</b>Kostenlose Demo mit Beispieldaten auf zackware.de – ohne Anmeldung. ZackGrundriss testest du 14 Tage als Windows-Programm.</div></div><div class="st"><i>3</i><div><b>Kaufen</b>Einmal zahlen. Du bekommst App, Anleitung und auf Wunsch den USB-Stick.</div></div><div class="st"><i>4</i><div><b>Loslegen</b>Ich helfe beim Einrichten – persönlich, ohne Callcenter.</div></div>
<div class="box"><b>Mehrere Apps?</b>Für zwei oder mehr Apps mache ich dir einen fairen Paketpreis.</div><div class="box"><b>Updates</b>Neue Funktionen und Anpassungen an neue Vorschriften gibt es mit dem freiwilligen Update-Paket.</div>
<div class="dk"><h3>Erst testen,<br><em>dann entscheiden.</em></h3><p>Michael Gieser · Kleiner Weg 5 · 26529 Osteel<br>WhatsApp <b>@zacksoftware</b><br>E-Mail <b>service@zackware.de</b><br>Web <b>zackware.de</b></p></div></div></div><div class="pf">© 2026 Michael Gieser – Osteel<span>{len(pairs)+3}</span></div></section>'''
pages.append(last)
css='''@page{size:A4;margin:0}*{box-sizing:border-box}body{margin:0;font-family:"Segoe UI",Inter,Arial,sans-serif;color:#1b2433;-webkit-print-color-adjust:exact;print-color-adjust:exact}
.pg{width:210mm;height:297mm;padding:13mm 14mm 14mm;position:relative;overflow:hidden;page-break-after:always;background:#fff}.pg:last-child{page-break-after:auto}
.kick{font-size:9px;letter-spacing:2.5px;color:#e2541b;font-weight:800;margin-bottom:4mm}
h1{font-size:40px;line-height:1.02;margin:0 0 4mm;letter-spacing:-.6px}h1 em,h2 em,h3 em{font-style:normal;color:#e2541b}
h2{font-size:22px;margin:0 0 2mm;letter-spacing:-.3px}h3{font-size:14px;margin:5mm 0 2.5mm}
.lead{font-size:12.5px;color:#4a5568;line-height:1.5;margin:0 0 5mm;max-width:170mm}
.cover{background:linear-gradient(180deg,#fff 0,#fff 80%,#ECEFF3 100%)}
.wl{display:grid;grid-template-columns:repeat(6,1fr);gap:.9mm 6mm;margin-top:.5mm}.wg{grid-column:span 6}.wg.half{grid-column:span 3}.wg.third{grid-column:span 2}.wg.half .ic{grid-template-columns:repeat(3,1fr)!important}.wg.half.q .ic{grid-template-columns:repeat(4,1fr)!important}.wg{border-left:4px solid var(--wc);padding-left:3mm}.wg h4{margin:0 0 1mm;font-size:12px;color:var(--wc);letter-spacing:.3px}
.wg .ic{display:grid;grid-template-columns:repeat(6,1fr);gap:2mm}.wg .ic div{display:flex;flex-direction:column;align-items:flex-start;font-size:9px;line-height:1.15}.wg .ic img{width:6.4mm;height:6.4mm;border-radius:1.6mm;margin-bottom:.3mm}.wg .ic b{font-size:9.5px}.wg .ic small{color:#6b778c;font-size:8px}
.ticks{display:flex;gap:4mm;margin:3mm 0;font-size:11px;font-weight:600;color:#1e7a4a}
.cf{position:absolute;left:14mm;right:14mm;bottom:8mm;display:flex;justify-content:space-between;align-items:flex-end;border-top:2px solid #f28c18;padding-top:3mm}.cf h2{font-size:21px}.cf p{margin:0;font-size:12px}.ct{text-align:right;font-size:11px;line-height:1.5}
.me{background:#0f2a4a;color:#fff;border-radius:10px;padding:4.5mm 7mm}.me h2{color:#fff}.me p{font-size:11.5px;line-height:1.55;color:#c9d6e8;margin:2mm 0 0}
.feats{display:grid;grid-template-columns:repeat(3,1fr);gap:3mm}.feats div{border:1px solid #e3e8f0;border-radius:7px;padding:2mm 3mm;font-size:9.5px;color:#5a6577}.feats b{display:block;font-size:11px;color:#1b2433;margin-bottom:.5mm}
.ixg{display:grid;grid-template-columns:1fr 1fr;gap:.3mm 6mm}.ix{display:flex;align-items:center;gap:2.5mm;border-bottom:1px dotted #ccd;padding:.15mm 0}.ix img{width:5.2mm;height:5.2mm;border-radius:1.4mm}.ix span{flex:1;font-size:10px;line-height:1.14}.ix small{display:block;color:#6b778c;font-size:8.5px}.ix em{font-style:normal;font-size:9.5px;color:#e2541b;font-weight:700}
i{font-style:normal;background:#e2541b;color:#fff;font-size:8px;border-radius:8px;padding:1px 5px;margin-left:5px;vertical-align:middle;font-weight:700}
.app{border-left:5px solid var(--wc);padding:1mm 0 0 5mm;margin-bottom:6mm;height:128mm;position:relative}
.wl2{font-size:9px;color:var(--wc);font-weight:800;letter-spacing:1.5px;text-transform:uppercase}
.ah{display:flex;align-items:center;gap:4mm;margin:1.5mm 0 2mm}.ah img{width:15mm;height:15mm;border-radius:3.5mm}.ah h2{margin:0;font-size:21px}.ah span{font-size:11px;color:#5a6577}.ah>div:nth-child(2){flex:1}
.pr{text-align:right}.pr b{display:inline-block;background:var(--ac);color:#fff;border-radius:16px;padding:1.5mm 4mm;font-size:16px}.pr small{display:block;font-size:8.5px;color:#6b778c;margin-top:1mm}
.ld{font-size:11px;color:#3a4556;line-height:1.5;margin:0 0 3mm}
.body{display:grid;grid-template-columns:1.25fr 1fr;gap:5mm;align-items:start}.shot{width:100%;height:66mm;object-fit:cover;object-position:top left;border-radius:6px;border:1px solid #dfe4ec;box-shadow:0 6px 18px rgba(0,0,0,.1)}
.body ul{margin:0;padding:0;list-style:none;font-size:10px;line-height:1.4}.body li{padding:1.2mm 0 1.2mm 5mm;border-bottom:1px solid #eef1f6;position:relative}.body li:before{content:"✓";position:absolute;left:0;color:#1e9e5a;font-weight:800}
.for{font-size:9.5px;color:#5a6577;margin:3mm 0 1mm}.web{font-size:9px;color:#8a94a6;margin:0;position:absolute;bottom:0}
.pf{position:absolute;left:14mm;right:14mm;bottom:7mm;font-size:8.5px;color:#9aa4b5;display:flex;justify-content:space-between}
.lc{display:grid;grid-template-columns:1.05fr 1fr;gap:8mm}.sm{font-size:10px;color:#5a6577;margin:0 0 2mm}
.pg2 h4{font-size:10px;margin:1.1mm 0 .3mm}.pl{display:flex;justify-content:space-between;align-items:center;font-size:9px;line-height:1.3;border-bottom:1px dotted #ccd;padding:.27mm 0}.pl small{color:#6b778c;margin-left:2mm;font-size:8.5px}.pl em{font-style:normal;font-weight:800}
.st{display:flex;gap:3mm;margin-bottom:3mm;font-size:10px;color:#4a5568}.st i{margin:0;width:7mm;height:7mm;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:11px;flex:none;padding:0}.st b{display:block;color:#1b2433;font-size:11px}
.box{background:#ECEFF3;border-radius:7px;padding:3mm;font-size:10px;margin:3mm 0;color:#4a5568}.box b{display:block;color:#1b2433}
.dk{background:#0f2a4a;color:#fff;border-radius:10px;padding:5mm;margin-top:4mm}.dk h3{color:#fff;margin:0 0 2mm;font-size:18px}.dk p{font-size:10.5px;line-height:1.6;color:#c9d6e8;margin:0}.dk b{color:#fff}
.pg2 h4{margin-top:1mm!important;margin-bottom:.3mm!important}.pl{padding-top:0!important;padding-bottom:0!important;line-height:1.22!important}'''
open(R+'.werkzeug/sammel.html','w').write(f'<!DOCTYPE html><html lang="de"><head><meta charset="utf-8"><style>{css}</style></head><body>{"".join(pages)}</body></html>')
print(len(pages),'pages')
