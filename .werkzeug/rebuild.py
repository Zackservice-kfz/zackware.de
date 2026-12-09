# Baut zackware.de neu auf: Startseite, Profi-Seite, Kopf/Fuß und "Passt dazu" auf allen Seiten.
# Aufruf im Hauptordner der Webseite:  python3 .werkzeug/rebuild.py
# Daten: .werkzeug/apps.json (Apps), WORLDS unten (Sortierung). © 2026 Michael Gieser – Osteel
import json, re, os, html, datetime
W = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(W)
rd = lambda p: open(os.path.join(R, p), encoding='utf-8').read()
wr = lambda p, s: open(os.path.join(R, p), 'w', encoding='utf-8').write(s)
APPS = json.load(open(os.path.join(W, 'apps.json'), encoding='utf-8')); A = {a['slug']: a for a in APPS}
e = lambda s: html.escape(str(s), quote=True)

# ---------- Welten (Sortierung der Apps) ----------
WORLDS = [
  ('firma', 'Firma & Handwerk', 'Für Betriebe, die anpacken', 'Angebote, Aufträge, Rechnungen, Lager und Kunden – für Handwerk, Kfz- und PC-Werkstatt, Handel und das ganze Büro.', '#E2541B', '#FF9A3D', 'brief',
   ['zackbuero', 'zackamt', 'zackeu', 'zackservice', 'zackservice-kfz', 'zackwerkstatt-it', 'hausmeister-pro', 'zackhandel', 'zackvertrieb']),
  ('vermieten', 'Vermieten & Gäste', 'Für Vermieter und Gastgeber', 'Mieter, Gäste, Buchungen, Kaution und Nebenkosten – ohne Zettelwirtschaft.', '#0E8C7E', '#38C9B2', 'house',
   ['zackmiete', 'zackmiete-pro', 'fewoverwaltung-pro']),
  ('energie', 'Haus & Energie', 'Für Hausbesitzer und Energieberater', 'Sanieren mit Plan: die richtige Reihenfolge, ehrliche Kosten, KfW- und BAFA-Förderung mit allen Fristen – und Handwerker-Angebote, die man vergleichen kann.', '#4C3FA0', '#FFC233', 'bolt',
   ['zackhaus', 'zackhaus-pro']),
  ('pflege', 'Pflege & Familie', 'Für Familien und Betreuungsdienste', 'Pflege zu Hause und Alltagsbegleitung: Leistungen der Pflegekasse im Blick, Pflegetagebuch, Einsätze mit Unterschrift und Abrechnung – ohne Papierchaos.', '#B4436C', '#FF8FB1', 'heart',
   ['zackpflege', 'zackpflege-pro']),
  ('natur', 'Tiere & Natur', 'Für draußen – auch ohne Netz', 'Hof, Pferde, Revier und Bienen: alles dokumentiert, direkt am Stall, auf dem Feld, im Wald oder am Bienenstand.', '#4F7A1F', '#9CCB3B', 'leaf',
   ['zackhof', 'hufschmied-pro', 'reitstall-pro', 'zackjagd', 'zackimker']),
  ('vereine', 'Vereine & Ehrenamt', 'Für Vorstand, Kasse und Mannschaft', 'Mitglieder, Beiträge, Kasse und Versammlung – plus alles, was euren Sport oder eure Wehr ausmacht.', '#C2185B', '#FF5C8A', 'people',
   ['zackverein', 'zackdart', 'zackbossel', 'zackangel', 'zackhafen', 'zackwehr']),
  ('profi', 'Für IT-Profis', 'Für IT-Abteilungen und Systemhäuser', 'Netzwerk-Scan und -Dokumentation, Admin-Werkzeugkoffer, IT-Projekte und Cyber Resilience Act ohne Cloud – nachweisbar, offline und auf dem Stick dabei.', '#4338CA', '#22D3EE', 'chip',
   ['nornet-pro', 'zackscan', 'zackadmin', 'zackprojekt-pro', 'zackcra']),
]
WORLD_OF = {s: w for w in WORLDS for s in w[7]}
assert set(WORLD_OF) == set(A), set(A) ^ set(WORLD_OF)
ORDER = [s for w in WORLDS for s in w[7]]

# ---------- Symbole ----------
P = {
 'arrow': '<path d="M5 12h14M13 6l6 6-6 6"/>', 'down': '<path d="M6 9l6 6 6-6"/>',
 'wa': '<path d="M4 20l1.3-4A8 8 0 1 1 8 18.7z"/><path d="M9 9.5c.3 2 2.3 4.2 4.5 4.6l1.2-1.2 1.8.9c-.2 1.3-1.2 2-2.5 1.8-3-.5-5.7-3.2-6.2-6.2-.2-1.3.5-2.3 1.8-2.5l.9 1.8z"/>',
 'mail': '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 7l9 6 9-6"/>', 'dl': '<path d="M12 4v11M7 10.5l5 5 5-5M4.5 20h15"/>',
 'brief': '<rect x="3" y="7" width="18" height="13" rx="2"/><path d="M8 7V5a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2M3 12h18"/>',
 'house': '<path d="M3 11l9-7 9 7v9a1 1 0 0 1-1 1h-5v-6h-6v6H4a1 1 0 0 1-1-1z"/>',
 'leaf': '<path d="M5 19c0-8 5-14 15-15-1 10-7 15-15 15z"/><path d="M5 19l7-7"/>',
 'people': '<circle cx="9" cy="8" r="3.2"/><path d="M3 20c.5-3.6 3-5.6 6-5.6s5.5 2 6 5.6"/><circle cx="17" cy="9" r="2.6"/><path d="M15.5 14.6c2.6-.4 4.9 1.3 5.5 4.4"/>',
 'chip': '<rect x="6" y="6" width="12" height="12" rx="2"/><path d="M9 2v4M15 2v4M9 18v4M15 18v4M2 9h4M2 15h4M18 9h4M18 15h4"/><rect x="9.5" y="9.5" width="5" height="5" rx="1"/>',
 'bolt': '<path d="M13 2.5 4.5 13.5h6.5l-1 8 8.5-11h-6.5z"/>',
 'heart': '<path d="M12 20s-7.5-4.6-7.5-10.2A4.3 4.3 0 0 1 12 7.3a4.3 4.3 0 0 1 7.5 2.5C19.5 15.4 12 20 12 20z"/>',
 'check': '<path d="M5 12.5l4.5 4.5L19 7.5"/>', 'noabo': '<path d="M4 4l16 16M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18z"/>',
 'wifi': '<path d="M2 8.5a15 15 0 0 1 20 0M5.5 12a10 10 0 0 1 13 0M9 15.5a5 5 0 0 1 6 0"/><circle cx="12" cy="19" r="1"/>',
 'lock': '<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/>',
 'win': '<path d="M3 5.5l7.5-1v7H3zM12.5 4.2 21 3v8.5h-8.5zM3 12.5h7.5v7L3 18.5zM12.5 12.5H21V21l-8.5-1.2z"/>',
 'devices': '<rect x="2" y="4" width="14" height="11" rx="1.5"/><path d="M6 19h6M9 15v4"/><rect x="17" y="9" width="5" height="11" rx="1"/>',
 'person': '<circle cx="12" cy="8" r="4"/><path d="M4 21c.8-4.2 4-6.5 8-6.5s7.2 2.3 8 6.5"/>',
 'menu': '<path d="M4 7h16M4 12h16M4 17h16"/>', 'shield': '<path d="M12 3l8 3v6c0 4.5-3.4 8.3-8 9-4.6-.7-8-4.5-8-9V6z"/><path d="M8.5 12l2.5 2.5 4.5-5"/>',
 'usb': '<path d="M9 2h6v6H9zM7 8h10v9a5 5 0 0 1-10 0z"/><path d="M10.5 4.5v1M13.5 4.5v1"/>', 'rack': '<rect x="4" y="3" width="16" height="18" rx="2"/><path d="M4 9h16M4 15h16M7.5 6h.01M7.5 12h.01M7.5 18h.01"/>',
 'monitor': '<rect x="2" y="4" width="20" height="13" rx="2"/><path d="M8 21h8M12 17v4"/>', 'globe': '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.5 2.7 3.8 5.7 3.8 9s-1.3 6.3-3.8 9c-2.5-2.7-3.8-5.7-3.8-9S9.5 5.7 12 3z"/>',
 'code': '<path d="M8 8l-4 4 4 4M16 8l4 4-4 4M13.5 5l-3 14"/>', 'euro': '<path d="M17 6.5A7 7 0 1 0 17 17.5M4 10h9M4 14h9"/>', 'spark': '<path d="M12 3v4M12 17v4M3 12h4M17 12h4M5.6 5.6l2.8 2.8M15.6 15.6l2.8 2.8M5.6 18.4l2.8-2.8M15.6 8.4l2.8-2.8"/>',
}
I = lambda n, c='i': f'<svg viewBox="0 0 24 24" class="{c}" aria-hidden="true">{P[n]}</svg>'
LOGO = '<svg viewBox="0 0 40 40" aria-hidden="true"><defs><linearGradient id="lg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FF8A3D"/><stop offset="1" stop-color="#E2541B"/></linearGradient></defs><rect width="40" height="40" rx="10" fill="url(#lg)"/><path d="M9.6 8.8H30.4V13.6L20.8 20H24.8L13.6 26.4H30.4V31.2H9.6V26.4L19.2 20H15.2L26.4 13.6H9.6Z" fill="#fff"/></svg>'

# ---------- Bausteine ----------
def header(pre, active=''):
    dd = ''.join(f'<a href="{pre}index.html#welt-{w[0]}" style="--wc:{w[4]};--wc2:{w[5]}"><span class="wi">{I(w[6])}</span><span><b>{e(w[1])}</b><small>{len(w[7])} {"App" if len(w[7]) == 1 else "Apps"} · {e(w[2])}</small></span></a>' for w in WORLDS)
    return (f'<header class="top"><div class="wrap"><a class="brand" href="{pre}index.html">{LOGO}<span>Zack<b>Ware</b></span></a>'
            f'<nav id="nav"><div class="dd"><a href="{pre}index.html#apps" class="ddt">Apps {I("down", "i s")}</a><div class="ddm">{dd}<a class="ddall" href="{pre}index.html#apps">Alle {len(ORDER)} Apps ansehen {I("arrow", "i s")}</a></div></div>'
            f'<a href="{pre}profi.html" class="pro{" on" if active == "profi" else ""}">{I("chip", "i s")} Für IT-Profis</a><a href="{pre}index.html#preise">Preise</a><a href="{pre}index.html#kein-abo">Kein Abo</a><a href="{pre}index.html#ueber-mich">Über mich</a>'
            f'<a class="btn sm" href="{pre}index.html#kontakt">{I("wa")} Kontakt</a></nav>'
            f'<button class="burger" aria-label="Menü" onclick="document.body.classList.toggle(\'open\')">{I("menu")}</button></div></header>')

def footer(pre):
    cols = ''.join(f'<div><h4><a href="{pre}index.html#welt-{w[0]}">{e(w[1])}</a></h4>' + ''.join(f'<a href="{pre}apps/{s}.html">{e(A[s]["name"])}</a>' for s in w[7]) + (f'<a href="{pre}profi.html">Profi-Bereich</a>' if w[0] == 'profi' else '') + '</div>' for w in WORLDS)
    return (f'<footer class="foot"><div class="wrap"><div class="ftop"><div><a class="brand light" href="{pre}index.html">{LOGO}<span>Zack<b>Ware</b></span></a><p>Software aus Ostfriesland. Einmal kaufen, für immer nutzen – ohne Abo, ohne Cloud.</p>'
            f'<p class="fc">Michael Gieser · Kleiner Weg 5 · 26529 Osteel<br><a href="mailto:zackservice@t-online.de">zackservice@t-online.de</a> · WhatsApp @zacksoftware</p></div></div>'
            f'<div class="fgrid">{cols}</div></div><div class="wrap fbot"><span>© 2026 Michael Gieser – Osteel</span><span><a href="{pre}impressum.html">Impressum</a> · <a href="{pre}datenschutz.html">Datenschutz</a> · <a href="{pre}sicherheit.html">Sicherheit</a></span></div></footer>')

SCRIPT = '''<script>document.querySelectorAll('#nav a').forEach(a=>a.addEventListener('click',()=>document.body.classList.remove('open')));
document.querySelectorAll('[data-zoom]').forEach(i=>i.addEventListener('click',()=>{const d=document.createElement('div');d.className='lb';d.innerHTML='<img src="'+i.src+'" alt="">';d.onclick=()=>d.remove();document.body.appendChild(d);}));
(function(){const t=document.querySelector('.top');const f=()=>t&&t.classList.toggle('sc',scrollY>10);addEventListener('scroll',f,{passive:true});f();
if(!('IntersectionObserver' in window)||matchMedia('(prefers-reduced-motion: reduce)').matches)return;document.documentElement.classList.add('rv');
const o=new IntersectionObserver(es=>es.forEach(x=>{if(x.isIntersecting){x.target.classList.add('in');o.unobserve(x.target)}}),{rootMargin:'0px 0px -8% 0px'});
document.querySelectorAll('.card,.feat,.wtile,.plgrp,.steps>div,.cmp,.getbox,.gal figure,.prof').forEach((el,i)=>{el.style.setProperty('--d',(i%3)*70+'ms');o.observe(el)});})();</script>'''

def card(s, pre):
    a, w = A[s], WORLD_OF[s]
    return (f'<a class="card app" data-w="{w[0]}" href="{pre}apps/{s}.html" style="--c:{a["color"]}"><span class="tag" style="--wc:{w[4]}">{e(w[1])}</span>'
            f'<div class="ah"><img src="{pre}img/{s}-icon.png" alt="" width="52" height="52" loading="lazy" decoding="async"><div><b>{e(a["name"])}{"<span class=new>NEU</span>" if a["new"] else ""}</b><span>{e(a["tagline"])}</span></div></div>'
            f'<div class="shotw"><img class="shot" src="{pre}img/{a["shot"]}" alt="Bildschirm von {e(a["name"])}" loading="lazy" decoding="async"></div><p>{e(a["text"])}</p>'
            f'<div class="af"><span class="price">{e(a["price"])}</span><span class="more">Ansehen {I("arrow")}</span></div></a>')

def related(s, pre):
    w = WORLD_OF[s]; same = [x for x in w[7] if x != s]
    if w[0] == 'profi': same = [x for x in w[7] if x != s] + ['zackbuero', 'zackvertrieb']
    i = ORDER.index(s); fill = [x for x in ORDER[i + 1:] + ORDER[:i] if x != s and x not in same and WORLD_OF[x][0] != 'profi']
    pick = (same + fill)[:3]
    return f'<h2 style="margin-top:48px">Das könnte dich auch interessieren</h2><div class="grid">' + ''.join(card(x, pre) for x in pick) + '</div>'

# ---------- Startseite ----------
def index():
    head = re.sub(r'\d+ Apps ohne Abo', f'{len(ORDER)} Apps ohne Abo', rd('.werkzeug/index_head.html'))
    if 'zackprojekt-pro.html' not in head: head = head.replace('"name": "NOR::NET Pro"}]}', '"name": "NOR::NET Pro"}, {"@type": "ListItem", "position": 20, "url": "https://zackware.de/apps/zackprojekt-pro.html", "name": "ZackProjekt Pro"}]}')
    if 'zackamt.html' not in head: head = head.replace('"name": "ZackProjekt Pro"}]}', '"name": "ZackProjekt Pro"}, {"@type": "ListItem", "position": 21, "url": "https://zackware.de/apps/zackamt.html", "name": "ZackAmt"}]}')
    if 'zackhof.html' not in head: head = head.replace('"name": "ZackAmt"}]}', '"name": "ZackAmt"}, {"@type": "ListItem", "position": 22, "url": "https://zackware.de/apps/zackhof.html", "name": "ZackHof"}]}')
    if 'zackpflege.html' not in head: head = head.replace('"name": "ZackHof"}]}', '"name": "ZackHof"}, {"@type": "ListItem", "position": 23, "url": "https://zackware.de/apps/zackpflege.html", "name": "ZackPflege"}, {"@type": "ListItem", "position": 24, "url": "https://zackware.de/apps/zackpflege-pro.html", "name": "ZackPflege Pro"}]}')
    if 'zackhaus.html' not in head: head = head.replace('"name": "ZackPflege Pro"}]}', '"name": "ZackPflege Pro"}, {"@type": "ListItem", "position": 25, "url": "https://zackware.de/apps/zackhaus.html", "name": "ZackHaus"}, {"@type": "ListItem", "position": 26, "url": "https://zackware.de/apps/zackhaus-pro.html", "name": "ZackHaus Pro"}]}')
    head = head.replace('<link rel="stylesheet" href="style.css">', '<link rel="stylesheet" href="style.css?v=4">')
    icons = ''.join(f'<a href="apps/{s}.html" title="{e(A[s]["name"])}"><img src="img/{s}-icon.png" alt="{e(A[s]["name"])}" width="54" height="54"></a>' for s in ORDER)
    tiles = ''.join(f'<a class="wtile" href="#welt-{w[0]}" style="--wc:{w[4]};--wc2:{w[5]}"><span class="wi">{I(w[6])}</span><b>{e(w[1])}</b><small>{e(w[2])}</small>'
                    f'<span class="wic">{"".join(f"<img src=img/{s}-icon.png alt=\"\" width=30 height=30 loading=lazy>" for s in w[7])}</span><span class="wn">{len(w[7])} {"App" if len(w[7]) == 1 else "Apps"} {I("arrow", "i s")}</span></a>' for w in WORLDS)
    worlds = ''
    for w in WORLDS:
        if w[0] == 'profi':
            a = A['nornet-pro']
            worlds += (f'<div class="world pro" id="welt-profi"><div class="prof"><div><span class="k">Profi-Bereich</span><h3>Für IT-Abteilungen und <em>Systemhäuser</em></h3>'
                       f'<p>{e(w[3])} Dazu: eigene Seite mit allem, was Admins wissen wollen – Datenschutz, Stick-Betrieb, Nachweise, englische Version.</p>'
                       f'<div class="term"><span>Signal-Tracer</span> · Beispiel<br><i>→</i> Switch SW-02 · Port 17<br><i>→</i> Patchfeld PF-A1 · Dose 2.14<br><i>→</i> PC im Büro Einkauf · VLAN 20<span class="cur">_</span></div>'
                       f'<div class="cta"><a class="btn" href="profi.html">Zum Profi-Bereich {I("arrow")}</a><a class="btn ghost dark" href="apps/nornet-pro.html">NOR::NET Pro ansehen</a></div></div>'
                       f'<a class="proshot" href="apps/nornet-pro.html"><img src="img/{a["shot"]}" alt="NOR::NET Pro – Netzwerk-Dokumentation" loading="lazy"><span class="price">{e(a["price"])}</span></a></div>'
                       f'<div class="prof" style="margin-top:56px"><div><span class="k">Neu im Profi-Bereich</span><h3>Jedes Netz durchschaut. <em>In wenigen Minuten.</em></h3>'
                       f'<p>ZackScan findet alle Geräte im Kundennetz mit Hersteller, Modell und Firmware, zeigt die Switch-Ports, bewertet die Sicherheit mit Ampel und macht daraus Kunden-Bericht, Angebot für ZackBüro und die Doku für NOR::NET Pro. Zusammen mit NOR::NET Pro 699 € statt 798 €.</p>'
                       f'<div class="term"><span>Switch-Port-Karte</span> · Beispiel<br><i>→</i> SW-02 · Port 7 · 1 Gbit/s · VLAN 20<br><i>→</i> HP-Buero · Drucker · Toner 18 %<br><i>→</i> Telnet offen · Befund rot<span class="cur">_</span></div>'
                       f'<div class="cta"><a class="btn" href="apps/zackscan.html">ZackScan ansehen {I("arrow")}</a><a class="btn ghost dark" href="demo/ZackScan_Demo.html" target="_blank" rel="noopener">Demo starten</a></div></div>'
                       f'<a class="proshot" href="apps/zackscan.html"><img src="img/{A["zackscan"]["shot"]}" alt="ZackScan – Netzwerk-Scanner" loading="lazy"><span class="price">{e(A["zackscan"]["price"])}</span></a></div>'
                       f'<div class="prof" style="margin-top:56px"><div><span class="k">Neu im Profi-Bereich</span><h3>Der Werkzeugkoffer. <em>Für jeden Einsatz.</em></h3>'
                       f'<p>ZackAdmin liest Logdateien und Mail-Header, erklärt 329 Fehlercodes, rechnet Subnetze, putzt kaputte Kundenlisten und baut Robocopy-, PowerShell- und Firewall-Befehle per Klick. Dazu 220 Befehle mit deinen Platzhaltern, Hilfen Schritt für Schritt – und der Einsatz-Bericht mit Stoppuhr und Unterschrift. Offline, auch vom Notfall-Stick.</p>'
                       f'<div class="term"><span>Ein Feld für alles</span> · Beispiel<br><i>→</i> 0x80070643 · Windows Update · Lösung<br><i>→</i> 192.168.20.77/27 · Netz .64 · 30 Hosts<br><i>→</i> Port 3389 · RDP · nie offen ins Internet<span class="cur">_</span></div>'
                       f'<div class="cta"><a class="btn" href="apps/zackadmin.html">ZackAdmin ansehen {I("arrow")}</a><a class="btn ghost dark" href="demo/ZackAdmin_Demo.html" target="_blank" rel="noopener">Demo starten</a></div></div>'
                       f'<a class="proshot" href="apps/zackadmin.html"><img src="img/{A["zackadmin"]["shot"]}" alt="ZackAdmin – Werkzeugkoffer für IT-Profis" loading="lazy"><span class="price">{e(A["zackadmin"]["price"])}</span></a></div>'
                       f'<div class="prof" style="margin-top:56px"><div><span class="k">Neu im Profi-Bereich</span><h3>IT-Projekte. Doku. Wartung. <em>Zack erledigt.</em></h3>'
                       f'<p>ZackProjekt Pro schreibt Handbücher nach ITIL, ISO 20000 und ISO 27001 per Assistent, macht Abnahme und Übergabe mit Unterschrift – und hilft dir danach, mit Wartungsverträgen, Quartalsberichten und Zertifikaten weiter zu verdienen. Mit Datenschutz-Assistent und NIS-2-Melde-Uhr.</p>'
                       f'<div class="term"><span>Prüfer-Check</span> · Beispiel<br><i>→</i> Servicetechniker-Handbuch · 18 von 18 Kapiteln ✓<br><i>→</i> Abnahme · von beiden unterschrieben ✓<br><i>→</i> Wartungsvertrag · 3.540 € pro Jahr<span class="cur">_</span></div>'
                       f'<div class="cta"><a class="btn" href="apps/zackprojekt-pro.html">ZackProjekt Pro ansehen {I("arrow")}</a><a class="btn ghost dark" href="demo/ZackProjekt_Pro_Demo.html" target="_blank" rel="noopener">Demo starten</a></div></div>'
                       f'<a class="proshot" href="apps/zackprojekt-pro.html"><img src="img/{A["zackprojekt-pro"]["shot"]}" alt="ZackProjekt Pro – IT-Projekte und Wartung" loading="lazy"><span class="price">{e(A["zackprojekt-pro"]["price"])}</span></a></div>'
                       f'<div class="prof" style="margin-top:56px"><div><span class="k">Neu im Profi-Bereich</span><h3>Cyber Resilience Act. <em>Bevor die Frist dich erwischt.</em></h3>'
                       f'<p>ZackCRA führt Software-, Elektronik- und Maschinenbauer vom CRA-Check bis zur Konformitätserklärung: SBOM einlesen und als CycloneDX/SPDX ausgeben, Risikoanalyse, Schwachstellen und Updates – und im Notfall das 24h-Cockpit mit fertigen Meldetexten.</p>'
                       f'<div class="term"><span>Notfall-Cockpit</span> · Beispiel<br><i>→</i> Frühwarnung · gesendet nach 5 Std. ✓<br><i>→</i> Schwachstellen-Meldung · noch 41 Std.<br><i>→</i> SBOM 3.2.1 · 9 Bestandteile · CycloneDX<span class="cur">_</span></div>'
                       f'<div class="cta"><a class="btn" href="apps/zackcra.html">ZackCRA ansehen {I("arrow")}</a><a class="btn ghost dark" href="demo/ZackCRA_Demo.html" target="_blank" rel="noopener">Demo starten</a></div></div>'
                       f'<a class="proshot" href="apps/zackcra.html"><img src="img/{A["zackcra"]["shot"]}" alt="ZackCRA – Cyber Resilience Act im Griff" loading="lazy"><span class="price">{e(A["zackcra"]["price"])}</span></a></div></div>')
            continue
        worlds += (f'<div class="world" id="welt-{w[0]}" style="--wc:{w[4]};--wc2:{w[5]}"><div class="wh"><span class="wi">{I(w[6])}</span><div><h3>{e(w[1])}</h3><p>{e(w[3])}</p></div><span class="wcount">{len(w[7])} Apps</span></div>'
                   f'<div class="grid">{"".join(card(s, "") for s in w[7])}</div></div>')
    plist = ''.join(f'<div class="plgrp" style="--wc:{w[4]}"><h4>{I(w[6], "i s")} {e(w[1])}</h4>' + ''.join(
        f'<a href="apps/{s}.html"><img src="img/{s}-icon.png" alt="" width="34" height="34" loading="lazy"><span><b>{e(A[s]["name"])}</b><small>{e(A[s]["tagline"])}</small></span><em>{e(A[s]["price"])}</em></a>' for s in w[7]) + '</div>' for w in WORLDS)
    feats = [('noabo', 'Kein Abo', 'Einmal zahlen, dauerhaft nutzen. Keine monatlichen Kosten, keine Gebühr pro Nutzer.'), ('wifi', 'Läuft offline', 'Auch im Funkloch, im Keller oder im Stall – ganz ohne Internet.'),
             ('lock', 'Daten bleiben bei dir', 'Keine Cloud, kein fremder Server. Alles liegt auf deinem Gerät.'), ('win', 'Windows-Programm', 'Als echtes Programm installieren – speichert alles von selbst.'),
             ('devices', 'PC, Tablet und Handy', 'Im Browser starten oder als App aufs Handy holen.'), ('person', 'Persönlich erreichbar', 'Kein Callcenter. Du sprichst direkt mit dem, der die App gebaut hat.')]
    body = f'''<main><section class="hero"><div class="blob b1"></div><div class="blob b2"></div><div class="blob b3"></div><div class="wrap hg"><div><span class="k lt">Profi-Werkzeuge für Praxis, Betrieb und IT.</span>
<h1 class="hs">ZackWare – Spezialisierte Fachsoftware.<br><em>Lokal. Dauerhaft. Ohne&nbsp;Abo.</em></h1>
<p class="lead">{len(ORDER)} spezialisierte Softwarelösungen aus Ostfriesland – lokal betrieben, offlinefähig und als echte Kauflizenz ohne Abo und Cloud-Zwang.</p>
<div class="cta"><a class="btn" href="#apps">Passende App finden {I("arrow")}</a><a class="btn ghost dark" href="profi.html">{I("chip")} Für IT-Profis</a></div>
<div class="ticks">{"".join(f"<span>{I('check', 'ck')}{t}</span>" for t in ["Kein Abo", "Läuft ohne Internet", "Daten bleiben bei dir", "Kostenlose Demo"])}</div></div>
<div class="hv"><img src="img/zackbuero-start.jpg" alt="ZackBüro – alles in einer App für kleine Firmen" class="h1i" fetchpriority="high"><img src="img/zackjagd-start.jpg" alt="Jagd-App ZackJagd – Revierkarte" class="h2i"><div class="hp">ab <b>149 €</b><small>einmalig · kein Abo</small></div></div></div>
<div class="marq" aria-label="Alle Apps"><div class="mtrack">{icons}{icons}</div></div></section>
<section class="stats"><div class="wrap sgrid"><div><b>{len(ORDER)}</b><span>Apps für echte Arbeit</span></div><div><b>0 €</b><span>Abo – nie</span></div><div><b>100 %</b><span>offline nutzbar</span></div><div><b>1</b><span>Ansprechpartner: ich</span></div></div></section>
<section class="sec alt" id="apps"><div class="wrap"><span class="k">Die Apps</span><h2>Finde deine App –<br><em>in sieben Bereichen.</em></h2><p class="lead">Wähle deinen Bereich. Jede App kannst du sofort kostenlos im Browser ausprobieren.</p>
<div class="wtiles">{tiles}</div>{worlds}
<div class="miss"><b>Deine Branche fehlt?</b> Sprich mich an – ich baue dir die passende App. <a href="#kontakt">Kontakt {I("arrow")}</a></div>
<p class="center"><a class="btn ghost" href="pdf/Alle_Apps_ZackWare.pdf" download>{I("dl")} Alle Apps als PDF</a></p></div></section>
<section class="sec" id="warum"><div class="wrap"><span class="k">Das haben alle Apps gemeinsam</span><h2>Gebaut für Leute, die arbeiten –<br><em>nicht für Leute, die Software verwalten.</em></h2>
<div class="feats">{"".join(f'<div class="feat">{I(i)}<h3>{t}</h3><p>{d}</p></div>' for i, t, d in feats)}</div></div></section>
{rd(".werkzeug/kein_abo.html").replace('class="sec" id="kein-abo"', 'class="sec alt" id="kein-abo"')}
<section class="sec" id="preise"><div class="wrap"><span class="k">Preise</span><h2>Alle Preise auf einen Blick</h2><p class="lead">Einmalpreis inklusive Anleitung und Windows-Programm – kein Abo, keine monatlichen Kosten. Mehrere Apps? Dann gibt es einen fairen Paketpreis.</p>
<div class="plist">{plist}</div></div></section>
{rd(".werkzeug/ende.html")}</main>'''
    body = re.sub(r'<svg viewBox="0 0 40 40" aria-hidden="true"><rect width="40" height="40" rx="10" fill="#F26B1D"/>.*?</svg>', LOGO, body, flags=re.S)
    wr('index.html', head + '</head><body class="home">\n' + header('') + body + footer('') + SCRIPT + '\n</body></html>\n')

# ---------- Profi-Seite ----------
def profi():
    a = A['nornet-pro']; d = 'NOR::NET Pro und ZackWare für IT-Abteilungen, Systemhäuser und IT-Dienstleister: Netzwerk-Dokumentation ohne Cloud, Stick-Betrieb, NIS2-Nachweis, kein Abo.'
    head = (f'<!doctype html>\n<html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Für IT-Profis – Netzwerk-Dokumentation ohne Cloud | ZackWare Pro</title>'
            f'<meta name="description" content="{e(d)}"><link rel="canonical" href="https://zackware.de/profi.html"><meta property="og:title" content="Für IT-Profis | ZackWare Pro"><meta property="og:description" content="{e(d)}">'
            f'<meta property="og:type" content="website"><meta property="og:url" content="https://zackware.de/profi.html"><meta property="og:image" content="https://zackware.de/img/og.jpg"><meta property="og:locale" content="de_DE"><meta property="og:site_name" content="ZackWare">'
            f'<meta name="theme-color" content="#0B1020"><link rel="icon" href="favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="style.css?v=4"></head><body class="prope">')
    why = [('lock', 'Keine Cloud, kein Drittland', 'Alles läuft lokal – auf dem Rechner, im eigenen Netz oder vom Stick. Es gehen keine Daten an mich oder an fremde Server.'),
           ('usb', 'Portabel auf dem Stick', 'Programm und Daten auf einem USB-Stick: im Serverraum, beim Kunden vor Ort, auf dem Admin-Notebook.'),
           ('shield', 'Nachweise auf Knopfdruck', 'Nachweisbericht für NIS2 und ISO 27001 und ein Änderungs-Planer – für Audit, Versicherung und Geschäftsführung.'),
           ('monitor', 'Mehrere Fenster und Monitore', 'Im Windows-Programm mehrere Fenster öffnen – Rack auf dem einen, Bauplan auf dem anderen Monitor. Alles bleibt synchron.'),
           ('euro', 'Einmal kaufen, keine Nutzergebühr', 'Keine Abo-Kosten pro Admin oder Standort. Für mehrere Standorte gibt es einen fairen Paketpreis.'),
           ('globe', 'Deutsch und Englisch', 'NOR::NET Pro gibt es auch in englischer Sprache – für internationale Teams und Kunden.')]
    feats = ['Rack-Ansicht mit allen Kabeln – ein Klick auf den Port zeigt sein Kabel', 'Bauplan je Etage – Geräte mit IP- und MAC-Adresse', 'Kabelliste und Signal-Tracer – vom Switch-Port bis zur Dose',
             'IPAM, VLAN-Matrix und Port Security', 'Ausfallrisiken (SPOF) und Digital Twin – wer ist betroffen, wenn etwas ausfällt?', 'Nachweisbericht NIS2 / ISO 27001 – dazu Änderungs-Planer']
    more = [('zackbuero', 'Fürs Büro des Systemhauses: Angebote, Aufträge, Rechnungen, Projekte und Zeiten.'), ('zackhandel', 'Für IT-Händler: Verkauf, Service-Aufträge, Software und Ankauf.'), ('zackvertrieb', 'Für den Vertrieb: Kontakte, Chancen und Wiedervorlagen im Blick.')]
    body = f'''<main><section class="phero"><div class="pgrid-bg"></div><div class="wrap phg"><div><nav class="crumb"><a href="index.html">Start</a> › Für IT-Profis</nav><span class="k lt">ZackWare Pro · für IT-Abteilungen &amp; Systemhäuser</span>
<h1>Dein Netzwerk.<br><em>Komplett dokumentiert.</em></h1><p class="lead">Racks, Kabel, Etagen, IP-Adressen und Ausfallrisiken in einer Datei – offline, ohne Cloud und ohne Abo. Gebaut für Admins, die Nachweise brauchen und keine weitere SaaS-Plattform.</p>
<div class="cta"><a class="btn" href="demo/NOR-NET_Pro_Demo.html" target="_blank" rel="noopener">Demo starten {I("arrow")}</a><a class="btn ghost dark" href="apps/nornet-pro.html">Alle Funktionen</a></div>
<div class="term big"><span>Signal-Tracer</span> · Beispiel: Switch SW-02, Port 17<br><i>→</i> Patchfeld PF-A1 · Port 17<br><i>→</i> Dose 2.14 · Büro Einkauf<br><i>→</i> PC-EK-03 · 10.20.4.37 · VLAN 20<span class="cur">_</span></div></div>
<div class="phv"><img src="img/{a["shot"]}" alt="NOR::NET Pro – Rack-Ansicht" data-zoom><img src="img/nornet-pro-img_ch_plan.jpg" alt="NOR::NET Pro – Bauplan" class="p2" data-zoom></div></div></section>
<section class="sec pdark"><div class="wrap"><span class="k lt">Warum Profis ZackWare einsetzen</span><h2>Software, die in <em>euer Netz</em> passt –<br>nicht umgekehrt.</h2>
<div class="feats">{"".join(f'<div class="feat">{I(i)}<h3>{t}</h3><p>{x}</p></div>' for i, t, x in why)}</div></div></section>
<section class="sec pdark2"><div class="wrap two"><div><span class="k lt">Das Netzwerk-Werkzeug</span><h2>NOR::NET Pro</h2><p class="lead">{e(a["text"])}</p><ul class="bl">{"".join(f"<li>{I('check', 'ck')}<span>{e(f)}</span></li>" for f in feats)}</ul>
<div class="cta"><a class="btn" href="apps/nornet-pro.html">Zur Produktseite {I("arrow")}</a><a class="btn ghost dark" href="pdf/NOR-NET_Pro_Anleitung.pdf" target="_blank">{I("dl")} Anleitung (PDF)</a></div></div>
<div class="getbox dk"><div class="pp"><img src="img/nornet-pro-icon.png" alt="" width="64" height="64"><div><b>NOR::NET Pro</b><small>Einzelplatz-Lizenz, einmalig</small></div><span class="price big">{e(a["price"])}</span></div>
<div class="g">{I("win")}<span><b>Windows-Programm</b><small>mit mehreren Fenstern und automatischer Sicherung</small></span></div><div class="g">{I("usb")}<span><b>Stick-Modus</b><small>Programm und Daten auf dem USB-Stick</small></span></div><div class="g">{I("globe")}<span><b>Deutsch und Englisch</b><small>beide Sprachversionen enthalten</small></span></div><div class="g">{I("code")}<span><b>Browser-Version</b><small>läuft in jedem aktuellen Browser, auch ohne Installation</small></span></div>
<a class="btn full" href="mailto:zackservice@t-online.de?subject=Anfrage%20NOR%3A%3ANET%20Pro">{I("mail")} Angebot anfordern</a><p class="small">Mehrere Standorte oder Kundennetze? Ich mache dir einen Paketpreis.</p></div></div></section>
<section class="sec pdark"><div class="wrap two"><div><span class="k lt">Der Scanner dazu</span><h2>ZackScan<span class=new>NEU</span></h2><p class="lead">Neues Kundennetz in wenigen Minuten erfasst: Geräte mit Hersteller, Modell und Firmware, Switch-Ports mit VLANs, Sicherheits-Ampel, Kunden-Bericht – und mit einem Klick als Projekt in NOR::NET Pro.</p><ul class="bl">{"".join(f"<li>{I('check', 'ck')}<span>{e(t)}</span></li>" for t in ["Switch-Port-Karte über SNMP v1/v2c, LLDP und CDP", "Sicherheits-Check mit Ampel – offene Dienste, alte Firmware, Zertifikate", "Freigabe mit Unterschrift, Prüfprotokoll mit SHA-256", "Übergabe an NOR::NET Pro: Schrank, Kabel, Bauplan und VLANs als neues Projekt", "Maßnahmen als Angebot an ZackBüro"])}</ul>
<div class="cta"><a class="btn" href="apps/zackscan.html">Zur Produktseite {I("arrow")}</a><a class="btn ghost dark" href="pdf/ZackScan_Anleitung.pdf" target="_blank">{I("dl")} Anleitung (PDF)</a></div></div>
<div class="getbox dk"><div class="pp"><img src="img/zackscan-icon.png" alt="" width="64" height="64"><div><b>ZackScan</b><small>Einzelplatz-Lizenz, einmalig</small></div><span class="price big">{e(A["zackscan"]["price"])}</span></div>
<div class="g">{I("win")}<span><b>Windows-Programm</b><small>mit eingebautem Scanner – nur für Windows</small></span></div><div class="g">{I("lock")}<span><b>Offline</b><small>Scan-Ergebnisse bleiben auf deinem Rechner</small></span></div><div class="g">{I("euro")}<span><b>Paket mit NOR::NET Pro</b><small>beide zusammen 699 € statt 798 €</small></span></div>
<a class="btn full" href="mailto:zackservice@t-online.de?subject=Anfrage%20ZackScan">{I("mail")} Angebot anfordern</a><p class="small">Netze bitte nur mit Erlaubnis des Betreibers scannen.</p></div></div></section>
<section class="sec pdark2"><div class="wrap two"><div><span class="k lt">Das zweite Werkzeug</span><h2>ZackProjekt Pro<span class=new>NEU</span></h2><p class="lead">IT-Projekte. Doku. Wartung. Zack erledigt. Handbücher per Assistent, Protokolle mit Unterschrift, Wartungsverträge, Datenschutz und NIS-2 – ohne Cloud, ohne Abo.</p><ul class="bl"><li><svg viewBox="0 0 24 24" class="ck" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg><span>★ Assistent schreibt Servicetechniker- und Entwicklerhandbuch</span></li><li><svg viewBox="0 0 24 24" class="ck" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg><span>Nach ITIL 4, ISO 20000, ISO 27001, BSI, DSGVO, NIS-2, GoBD, ISO 9001</span></li><li><svg viewBox="0 0 24 24" class="ck" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg><span>Abnahme, Übergabe, Wartung und Restore-Test – am Tablet unterschrieben</span></li><li><svg viewBox="0 0 24 24" class="ck" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg><span>Wartungsplan mit Vertragswert, Kündigungs-Cockpit, Lizenz-Abgleich</span></li><li><svg viewBox="0 0 24 24" class="ck" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg><span>Quartalsbericht, Restore- und Schulungs-Zertifikat, Notfallhandbuch</span></li><li><svg viewBox="0 0 24 24" class="ck" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg><span>Datenschutz-Assistent, Datenpannen-Uhr, NIS-2-Sicherheitsmappe</span></li></ul>
<div class="cta"><a class="btn" href="apps/zackprojekt-pro.html">Zur Produktseite <svg viewBox="0 0 24 24" class="i" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg></a><a class="btn ghost dark" href="pdf/ZackProjekt_Pro_Anleitung.pdf" target="_blank"><svg viewBox="0 0 24 24" class="i" aria-hidden="true"><path d="M12 4v11M7 10.5l5 5 5-5M4.5 20h15"/></svg> Anleitung (PDF)</a></div></div>
<div class="getbox dk"><div class="pp"><img src="img/zackprojekt-pro-icon.png" alt="" width="64" height="64"><div><b>ZackProjekt Pro</b><small>Einzelplatz-Lizenz, einmalig</small></div><span class="price big">499 €</span></div>
<div class="g"><svg viewBox="0 0 24 24" class="i" aria-hidden="true"><path d="M3 5.5l7.5-1v7H3zM12.5 4.2 21 3v8.5h-8.5zM3 12.5h7.5v7L3 18.5zM12.5 12.5H21V21l-8.5-1.2z"/></svg><span><b>Windows-Programm</b><small>mehrere Fenster, automatische Sicherung</small></span></div><div class="g"><svg viewBox="0 0 24 24" class="i" aria-hidden="true"><path d="M9 2h6v6H9zM7 8h10v9a5 5 0 0 1-10 0z"/><path d="M10.5 4.5v1M13.5 4.5v1"/></svg><span><b>Stick-Modus</b><small>Programm und Daten auf dem USB-Stick</small></span></div><div class="g"><svg viewBox="0 0 24 24" class="i" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.5 2.7 3.8 5.7 3.8 9s-1.3 6.3-3.8 9c-2.5-2.7-3.8-5.7-3.8-9S9.5 5.7 12 3z"/></svg><span><b>Deutsch und Englisch</b><small>beide Sprachversionen enthalten</small></span></div><div class="g"><svg viewBox="0 0 24 24" class="i" aria-hidden="true"><path d="M8 8l-4 4 4 4M16 8l4 4-4 4M13.5 5l-3 14"/></svg><span><b>Browser-Version</b><small>läuft in jedem aktuellen Browser, auch ohne Installation</small></span></div>
<a class="btn full" href="mailto:zackservice@t-online.de?subject=Anfrage%20ZackProjekt%20Pro"><svg viewBox="0 0 24 24" class="i" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 7l9 6 9-6"/></svg> Angebot anfordern</a><p class="small">Mehrere Standorte oder Kundennetze? Ich mache dir einen Paketpreis.</p></div></div></section>
<section class="sec pdark"><div class="wrap two"><div><span class="k lt">Das dritte Werkzeug</span><h2>ZackCRA<span class=new>NEU</span></h2><p class="lead">Cyber Resilience Act und Maschinenverordnung im Griff – für Software-Häuser, Elektronik-, Steuerungs- und Maschinenbauer. Ohne Cloud, ohne Abo.</p><ul class="bl">{"".join(f"<li>{I('check', 'ck')}<span>{e(t)}</span></li>" for t in ["CRA-Check und Produktklasse – Selbstprüfung oder Prüfstelle?", "SBOM aus package.json, requirements.txt, go.mod, Cargo.lock, CycloneDX, SPDX – Ausgabe als CycloneDX und SPDX", "Schwachstellen-Abgleich mit osv.dev und Scannern, Sicherheitsupdates mit Nachweis", "24h-Notfall-Cockpit: Frühwarnung, 72-h-Meldung, Abschlussbericht mit Meldetexten", "Risikoanalyse, 22 Anforderungen, Konformitätserklärung, Nutzerinfo", "Maschinenverordnung: Software-Stand und Eingriffs-Protokoll"])}</ul>
<div class="cta"><a class="btn" href="apps/zackcra.html">Zur Produktseite {I("arrow")}</a><a class="btn ghost dark" href="pdf/ZackCRA_Anleitung.pdf" target="_blank">{I("dl")} Anleitung (PDF)</a></div></div>
<div class="getbox dk"><div class="pp"><img src="img/zackcra-icon.png" alt="" width="64" height="64"><div><b>ZackCRA</b><small>Einzelplatz-Lizenz, einmalig</small></div><span class="price big">{e(A["zackcra"]["price"])}</span></div>
<div class="g">{I("win")}<span><b>Windows-Programm</b><small>mit automatischer Sicherung</small></span></div><div class="g">{I("usb")}<span><b>Stick-Modus</b><small>Programm und Daten auf dem USB-Stick</small></span></div><div class="g">{I("lock")}<span><b>Offline</b><small>SBOM und Meldefälle bleiben auf deinem Rechner</small></span></div>
<a class="btn full" href="mailto:zackservice@t-online.de?subject=Anfrage%20ZackCRA">{I("mail")} Angebot anfordern</a><p class="small">Mehrere Produkte oder Standorte? Ich mache dir einen Paketpreis.</p></div></div></section>
<section class="sec pdark2"><div class="wrap two"><div><span class="k lt">Für jeden Einsatz</span><h2>ZackAdmin<span class=new>NEU</span></h2><p class="lead">Der Werkzeugkoffer für Admins und Techniker: Fehler finden, Daten reparieren, Befehle bauen, Netze rechnen – und den Einsatz sauber dokumentieren. Kein Kunden-Log verlässt das Gerät.</p><ul class="bl">{"".join(f"<li>{I('check', 'ck')}<span>{e(t)}</span></li>" for t in ["Log-Detektiv mit Zeitleiste und häufigsten Meldungen, Config-Vergleich", "Ausgabe erklären: ipconfig, netstat, systeminfo, SMART – Auffälliges markiert", "329 Fehlercodes: Bluescreen, Windows Update, Win32, Kerberos, Ereignis-IDs", "E-Mail-Header, SPF/DMARC-Einträge und DMARC-Berichte lesen", "Daten-Putzer für kaputte Umlaute, Datumsformate, PLZ und Doppelte", "220 Befehle mit Platzhaltern, Befehls-Baukasten, 12 Hilfen Schritt für Schritt", "Subnetz, IPv6, VLAN-Plan, RAID, USV, MAC-Hersteller, Zertifikate", "Einsatz-Bericht mit Stoppuhr, Checkliste und Unterschrift"])}</ul>
<div class="cta"><a class="btn" href="apps/zackadmin.html">Zur Produktseite {I("arrow")}</a><a class="btn ghost dark" href="pdf/ZackAdmin_Anleitung.pdf" target="_blank">{I("dl")} Anleitung (PDF)</a></div></div>
<div class="getbox dk"><div class="pp"><img src="img/zackadmin-icon.png" alt="" width="64" height="64"><div><b>ZackAdmin</b><small>Einzelplatz-Lizenz, einmalig</small></div><span class="price big">{e(A["zackadmin"]["price"])}</span></div>
<div class="g">{I("win")}<span><b>Windows-Programm</b><small>mit automatischer Sicherung</small></span></div><div class="g">{I("usb")}<span><b>Notfall-Stick</b><small>App und Daten auf dem USB-Stick, läuft im Browser</small></span></div><div class="g">{I("lock")}<span><b>Offline</b><small>Logs, Header und Kundenlisten bleiben auf dem Gerät</small></span></div>
<a class="btn full" href="mailto:zackservice@t-online.de?subject=Anfrage%20ZackAdmin">{I("mail")} Angebot anfordern</a><p class="small">Mehrere Techniker? Ich mache dir einen Paketpreis.</p></div></div></section>
<section class="sec pdark"><div class="wrap"><span class="k lt">Auch im Haus</span><h2>Für das Büro hinter der IT</h2><p class="lead">Systemhäuser und IT-Dienstleister haben auch Kunden, Angebote und Rechnungen. Diese Apps passen dazu:</p>
<div class="grid">{"".join(card(s, "").replace("<p>" + e(A[s]["text"]) + "</p>", "<p>" + e(t) + "</p>") for s, t in more)}</div></div></section>
<section class="sec pdark2"><div class="wrap"><span class="k lt">So läuft es ab</span><h2>In vier Schritten <em>produktiv</em></h2><div class="steps">
<div class="step"><i>1</i><b>Demo testen</b><p>Im Browser, mit Beispiel-Netzwerk, ohne Anmeldung.</p></div><div class="step"><i>2</i><b>Kurz sprechen</b><p>Welche Standorte, wie viele Arbeitsplätze, welche Nachweise?</p></div>
<div class="step"><i>3</i><b>Lizenz bekommen</b><p>Paket mit Programm, Anleitung und Rechnung – per Mail oder auf Stick.</p></div><div class="step"><i>4</i><b>Dokumentieren</b><p>Racks und Etagen anlegen – ab dann wächst die Doku mit.</p></div></div></div></section>
<section class="sec dark" id="kontakt"><div class="wrap ct"><div><span class="k">Kontakt für Profis</span><h2>Lass uns über<br><em>dein Netz</em> sprechen.</h2><p class="lead">Fragen zu Funktionen, Lizenzen oder einer Vorführung? Schreib mir – du bekommst die Antwort direkt vom Entwickler.</p></div>
<div class="cbox"><a href="mailto:zackservice@t-online.de">{I("mail")}<span><small>E-Mail</small>zackservice@t-online.de</span></a><a>{I("wa")}<span><small>WhatsApp – in WhatsApp nach diesem Namen suchen</small>@zacksoftware</span></a>
<div class="who"><b>Michael Gieser</b><br>Kleiner Weg 5 · 26529 Osteel</div></div></div></section></main>'''
    wr('profi.html', head + '\n' + header('', 'profi') + sup(body, '') + footer('') + SCRIPT + '\n</body></html>\n')

# ---------- Kopf und Fuß auf allen anderen Seiten ----------
HDR = re.compile(r'<header class="top">.*?</header>', re.S); FTR = re.compile(r'<footer class="foot">.*?</footer>', re.S)
SCR = re.compile(r'<script>document\.querySelectorAll\(\'#nav a\'\).*?</script>', re.S)
def sup(s, pre):
    if 'class="g sup"' in s: return s
    line = f'<div class="g sup">{I("shield")}<span><b>Sicherheitsupdates kostenlos</b><small>mindestens 5 Jahre ab Kauf · <a href="{pre}sicherheit.html">mehr dazu</a></small></span></div>'
    return s.replace('<a class="btn full"', line + '<a class="btn full"')

def frame(path, pre):
    s = rd(path); s = HDR.sub(lambda m: header(pre), s, 1); s = FTR.sub(lambda m: footer(pre), s, 1); s = SCR.sub(lambda m: SCRIPT, s, count=1)
    s = re.sub(r'href="(\.\./)?style\.css(\?v=\d+)?"', f'href="{pre}style.css?v=4"', s)
    if path.startswith('apps/'):
        slug = path[5:-5]; w = WORLD_OF[slug]
        s = re.sub(r'<nav class="crumb">.*?</nav>', f'<nav class="crumb"><a href="../index.html">Start</a> › <a href="{"../profi.html" if w[0] == "profi" else "../index.html#welt-" + w[0]}">{e(w[1])}</a> › {e(A[slug]["name"])}</nav>', s, count=1, flags=re.S)
        s = re.sub(r'<h2 style="margin-top:48px">Das könnte dich auch interessieren</h2><div class="grid">.*?</div></div></section>', lambda m: related(slug, '../') + '</div></section>', s, count=1, flags=re.S)
        s = sup(s, pre)
        s = s.replace('<body>', f'<body class="appage w-{w[0]}">', 1)
        s = re.sub(r'<body class="appage[^"]*">', f'<body class="appage w-{w[0]}">', s, count=1)
    wr(path, s)

def sitemap():
    t = datetime.date.today().isoformat(); urls = ['', 'profi.html', 'impressum.html', 'datenschutz.html', 'sicherheit.html'] + [f'apps/{s}.html' for s in ORDER]
    wr('sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + ''.join(f'<url><loc>https://zackware.de/{u}</loc><lastmod>{t}</lastmod></url>' for u in urls) + '</urlset>\n')

# ---------- Wartung: Seite fuer Besucher zu, Zugang nur mit Code ----------
GATE = re.compile(r'<script id="zwgate">.*?</script>', re.S)
def wartung():
    cfg = json.load(open(os.path.join(W, 'wartung.json'), encoding='utf-8'))
    c = cfg['code']
    js = ('<script id="zwgate">(function(){var k="zw_zugang",c="' + c + '",ok=location.search.indexOf("zugang="+c)>-1;'
          'try{if(ok)localStorage.setItem(k,c);else ok=localStorage.getItem(k)===c}catch(e){}'
          'if(!ok){document.documentElement.style.display="none";location.replace("/wartung.html")}})();</script>')
    files = ['index.html', 'profi.html'] + [f'apps/{s}.html' for s in ORDER]
    for f in files:
        t = GATE.sub('', rd(f))
        if cfg.get('an'): t = t.replace('<meta charset="utf-8">', '<meta charset="utf-8">' + js, 1)
        wr(f, t)
    return cfg.get('an')

if __name__ == '__main__':
    index(); profi()
    for f in ['impressum.html', 'datenschutz.html', 'sicherheit.html', '404.html']: frame(f, '/' if f == '404.html' else '')
    for s in ORDER: frame(f'apps/{s}.html', '../')
    sitemap(); print('fertig:', len(ORDER), 'App-Seiten'); print('WARTUNG AN – Webseite fuer Besucher zu' if wartung() else 'Webseite offen')
