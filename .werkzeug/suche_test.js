// Testreihe für den App-Finder. Aufruf im Ordner der Webseite:  node .werkzeug/suche_test.js
// Je Fall steht fest, welche App kommen MUSS (soll) – Treffer = sie ist auf Platz 1.
// "auch" = darf zusätzlich auf Platz 2/3 stehen, wird aber nicht gezählt. © 2026 Michael Gieser – Osteel
require('../suche.js');
var S = globalThis.ZWS;
var FAELLE = [
  // Handwerk & Firma
  ['Ich habe einen Hausmeisterdienst und brauche Rechnungen und Winterdienst-Nachweise', 'hausmeister-pro'],
  ['wir machen objektbetreuung, schnee räumen und rasen mähen für mehrere wohnanlagen', 'hausmeister-pro'],
  ['Hausmeisterservise mit Schlüsselverwaltung', 'hausmeister-pro'],
  ['Ich hab ne kleine Autowerkstatt und will Rechnungen schreiben', 'zackservice-kfz'],
  ['Kfz Meister, freie Werkstatt, TÜV Erinnerung an Kunden und Reifeneinlagerung', 'zackservice-kfz'],
  ['schrauber mit kleiner werkstatt, kennzeichen eingeben und auto ist da', 'zackservice-kfz'],
  ['Malerbetrieb mit 3 Gesellen, Angebote und Aufmaß', 'zackservice'],
  ['Fliesenleger sucht einfache Rechnungssoftware', 'zackservice'],
  ['Ich bin Gärtner und mache Gartenpflege, brauch Stundenzettel und Rechnungen', 'zackservice'],
  ['Reinigungsfirma, Unterschrift vom Kunden am Handy', 'zackservice'],
  ['Elektriker, wir machen E-Check und DGUV V3 Prüfungen mit Prüfplaketten', 'zackelektro'],
  ['Elecktrobetrieb Messprotokoll Anlagenprüfung', 'zackelektro'],
  ['Architekturbüro, Honorar nach HOAI und Kostenberechnung nach DIN 276', 'zackplan'],
  ['Ich repariere Handys und Laptops und brauch einen Annahmeschein mit Unterschrift', 'zackwerkstatt-it'],
  ['kleiner Laden mit Ladenkasse, Kassenbuch und Tagesabschluss', 'zackhandel'],
  ['Handelsvertreter, will meine Kunden und Wiedervorlagen im Blick behalten, Provisionen', 'zackvertrieb'],
  ['Kleine Firma mit 6 Leuten, Lager, Lieferscheine, Mahnungen und Urlaubsplanung', 'zackbuero'],
  ['Bestattungsinstitut, Fristen beim Standesamt und Kühlzellen', 'zackbestatter'],
  // Vermieten
  ['Nebenkostenabrechnung für meine Mieter im Mehrfamilienhaus', 'zackmiete'],
  ['Ich vermiete zwei Wohnungen und will sehen wer die Miete bezahlt hat', 'zackmiete'],
  ['Wir vermieten einen Laden und Büros mit Umsatzsteuer, Indexmiete', 'zackmiete-pro'],
  ['Ferienwohnung an der Nordsee, Belegungsplan und Kurtaxe', 'fewoverwaltung-pro'],
  ['Wir haben 3 Fewos und Monteurzimmer, Buchungen und Endreinigung planen', 'fewoverwaltung-pro'],
  // Tiere & Natur
  ['Hufschmied, Touren planen und Rechnung direkt im Stall', 'hufschmied-pro'],
  ['Pensionsstall mit 30 Einstellern, Boxenmiete abrechnen und Reitstunden', 'reitstall-pro'],
  ['Ich bin Jäger und Revierpächter, Streckenliste und Abschussplan', 'zackjagd'],
  ['Hobbyimker mit 12 Völkern, Varroa und Honigetiketten', 'zackimker'],
  ['Ich züchte Golden Retriever, Welpen, Deckrüde und Ahnentafel', 'zackzucht'],
  ['Katzenzucht Maine Coon, Kitten verkaufen mit Kaufvertrag', 'zackzucht'],
  ['Hündin ist läufig, wann decken und wann kommt der Wurf', 'zackzucht'],
  ['Milchviehbetrieb, Düngeverordnung, Sperrfristen und HIT Meldungen', 'zackhof'],
  ['landwirt ackerbau pflanzenschutz dokumentieren', 'zackhof'],
  ['Rinderzucht, welcher Bulle passt zu welcher Kuh, Inzucht vermeiden', 'zackhof'],
  ['Besamung und Deckregister für Milchkühe', 'zackhof'],
  // Vereine
  ['Mitgliederverwaltung und Beiträge per SEPA für unseren Sportverein', 'zackverein'],
  ['Unser Dartverein braucht Liga, Spielplan und einen Scorer', 'zackdart'],
  ['Boßelverein in Ostfriesland, Punktspiele und Boßelzettel', 'zackbossel'],
  ['Angelverein: Fangbuch, Gastkarten und Erlaubnisscheine', 'zackangel'],
  ['Segelclub mit Liegeplätzen, Gastliegern und Krantag', 'zackhafen'],
  ['Freiwillige Feuerwehr, Einsatzberichte und Atemschutz', 'zackwehr'],
  ['ortsbrandmeister dienstplan und geräteprüfung', 'zackwehr'],
  // Pflege & Familie
  ['Ich pflege meine Mutter zu Hause, Pflegegrad 3, will kein Geld der Pflegekasse verschenken', 'zackpflege'],
  ['Alltagsbegleitung nach 45a, Abrechnung mit der Pflegekasse über den Entlastungsbetrag', 'zackpflege-pro'],
  ['Vorsorgevollmacht, Testament und Passwörter für die Kinder an einem Ort', 'zacknotfall'],
  // Haus & Energie
  ['Altes Haus gekauft, will dämmen und Wärmepumpe, welche Förderung von KfW und BAFA', 'zackhaus'],
  ['Energieberater, Konzept mit Wärmepumpe, PV und Wallbox für Kunden mit Förderung', 'zackhaus-pro'],
  // Recht & Normen
  ['Rechtsanwalt, Fristenkontrolle und RVG-Abrechnung', 'zackanwalt'],
  ['Berufsbetreuerin, Vergütungsanträge nach VBVG', 'zackbetreuer'],
  ['Bausachverständiger, Gerichtsgutachten und JVEG-Rechnung', 'zackgutachter'],
  ['Wir wollen ISO 9001 zertifiziert werden, internes Audit', 'zackqm'],
  ['Behördenbriefe verstehen und Steuerfristen nicht verpassen', 'zackamt'],
  ['Onlineshop auf Etsy, GPSR und Verpackungsregister LUCID', 'zackeu'],
  // IT
  ['Netzwerkdokumentation mit Racks, Patchfeldern und VLANs', 'nornet-pro'],
  ['netzwerk beim kunden scannen und alle geräte finden', 'zackscan'],
  ['Admin Werkzeug für Logs, Bluescreen Fehlercodes und Subnetz rechnen', 'zackadmin'],
  ['IHK Projektarbeit Fachinformatiker Dokumentation', 'zackprojekt-pro'],
  ['Wir bauen Elektronik mit Firmware, Cyber Resilience Act und SBOM', 'zackcra'],
  // ---- Zweite Reihe (blind geschrieben, erst danach verbessert): Umgangssprache, Tippfehler, indirekt ----
  ['hab nen hausmeisterbetrieb, muss im winter nachweisen wann gestreut wurde', 'hausmeister-pro'],
  ['Wir kümmern uns um 40 Wohnanlagen: Treppenhaus, Mülltonnen, Grünpflege', 'hausmeister-pro'],
  ['meine werkstat braucht was für TÜV termine und ölwechsel', 'zackservice-kfz'],
  ['Reifenhändler mit Einlagerung von 500 Rädersätzen', 'zackservice-kfz'],
  ['Dachdeckerbetrieb, Angebote und Rechnungen, ab und zu Regieberichte', 'zackservice'],
  ['bin tischlermeister und hasse papierkram, will angebote schnell fertig haben', 'zackservice'],
  ['Elektroinstalation, Prüfung ortsveränderlicher Geräte beim Kunden', 'zackelektro'],
  ['Ingeneurbüro Tragwerksplanung Honorarabrechnung', 'zackplan'],
  ['Handywerkstatt, Display und Akku Reparaturen, Kunden per WhatsApp informieren', 'zackwerkstatt-it'],
  ['Fahrradladen mit Kasse und Reparaturannahme', 'zackhandel'],
  ['Versicherungsmakler, will keinen Kunden vergessen und jeden Morgen wissen wen ich anrufen muss', 'zackvertrieb'],
  ['Ich vermiete meine Einliegerwohnung und will die Betriebskosten abrechnen', 'zackmiete'],
  ['vermiete ferienhaus auf norderney über booking und airbnb', 'fewoverwaltung-pro'],
  ['Barhufbearbeiterin, Hufakte mit Fotos', 'hufschmied-pro'],
  ['Reiterhof mit Schulpferden und Reitunterricht für Kinder', 'reitstall-pro'],
  ['Jagdpächter, Drückjagd planen und Wildbret verkaufen', 'zackjagd'],
  ['ich habe bienen im garten und will honig verkaufen', 'zackimker'],
  ['Bauer mit Kühen, Kälber melden und Tierarzt Medikamente dokumentieren', 'zackhof'],
  ['Kassenwart im Kleingartenverein, Spendenquittungen und Jahreshauptversammlung', 'zackverein'],
  ['Kneipenmannschaft Steeldart Liga', 'zackdart'],
  ['Klootschießer Verein Einzelwerfen', 'zackbossel'],
  ['Gewässerwart, Besatz und Fangmeldungen der Mitglieder', 'zackangel'],
  ['Yachtclub Winterlager und Kranen', 'zackhafen'],
  ['Feuerwer Atemschutzgeräteträger G26 Untersuchung', 'zackwehr'],
  ['Mein Vater hat Demenz, wir pflegen ihn zuhause und wollen Verhinderungspflege beantragen', 'zackpflege'],
  ['Seniorenbetreuung als Nebenjob, Rechnungen an die Pflegekasse', 'zackpflege-pro'],
  ['Was passiert wenn ich sterbe – meine Familie soll alle Konten und Versicherungen finden', 'zacknotfall'],
  ['Unsere Ölheizung ist alt, lohnt sich eine Wärmepumpe und was gibt es an Zuschuss', 'zackhaus'],
  ['SHK Betrieb, Kunden Wärmepumpen mit Förderung verkaufen', 'zackhaus-pro'],
  ['kanzlei mit 3 anwälten, beA und Akten', 'zackanwalt'],
  ['rechtliche Betreuung, Berichte ans Betreuungsgericht', 'zackbetreuer'],
  ['Kfz-Sachverständiger, Gutachten fürs Gericht abrechnen', 'zackgutachter'],
  ['Unser Kunde will dass wir nach ISO zertifiziert sind, Reklamationen 8D', 'zackqm'],
  ['Brief vom Finanzamt nicht verstanden, Einspruch schreiben', 'zackamt'],
  ['Ich verkaufe Seife auf Amazon, welche EU Pflichten habe ich', 'zackeu'],
  ['IT-Dienstleister, Serverschrank und Kabel dokumentieren', 'nornet-pro'],
  ['welche Geräte hängen im Netz bei meinem neuen Kunden, Sicherheitscheck', 'zackscan'],
  ['Mail Header prüfen ob Phishing, DKIM SPF', 'zackadmin'],
  ['Wartungsverträge für IT Kunden und Betriebshandbuch', 'zackprojekt-pro'],
  ['wir entwickeln smart home geräte, was müssen wir wegen CRA tun', 'zackcra'],
  ['Alles für mein Büro: Kunden, Angebote, Rechnungen, Lager und Personal', 'zackbuero'],
  ['Bestatter Trauerdruck und Vorsorgeverträge', 'zackbestatter'],
  // ---- Grenzfälle (nach Durchsicht ergänzt) ----
  ['PC Werkstatt mit Annahme und Abholung', 'zackwerkstatt-it'],
  ['Kfz Werkstatt', 'zackservice-kfz'],
  ['Senioren betreuen und mit der Pflegekasse abrechnen', 'zackpflege-pro'],
  ['zackbüro', 'zackbuero'],
  ['NOR-NET', 'nornet-pro'],
  ['Reiterhof mit Reitunterricht für Kinder', 'reitstall-pro'],
];
// Fälle, in denen es KEINE sichere App gibt: dann darf nichts "Beste Wahl" sein
var NICHTS = ['Ich suche ein Rezept für Grünkohl', 'Wie wird das Wetter morgen', 'asdf qwer', 'Fußball Ergebnisse von gestern', 'Ich will ein Videospiel spielen'];

var ok = 0, top3 = 0, fehl = [];
FAELLE.forEach(function (f, i) {
  var r = S.search(f[0]), got = r.map(function (x) { return x.slug; });
  if (got[0] === f[1]) ok++; else fehl.push([i + 1, f[0], f[1], got.join(', ') || '(nichts)']);
  if (got.indexOf(f[1]) > -1) top3++;
  if (process.argv[2] === '-v') console.log((got[0] === f[1] ? 'OK  ' : 'FEHL') + ' ' + f[0] + '\n      -> ' + r.map(function (x) { return x.slug + ' ' + x.score + ' [' + x.reasons.join(', ') + ']'; }).join(' | '));
});
var nOk = 0;
NICHTS.forEach(function (q) { var r = S.search(q); var bad = r.length && r[0].sicher; if (!bad) nOk++; else fehl.push(['-', q, '(nichts sicher)', r.map(function (x) { return x.slug + ' ' + x.score; }).join(', ')]); });
var zz = FAELLE.concat(NICHTS.map(function (q) { return [q]; })).some(function (f) { return S.search(f[0]).some(function (x) { return /zentrale/i.test(x.slug + x.name); }); }) || S.data.apps.some(function (a) { return /zentrale/i.test(a.s + a.n); });
fehl.forEach(function (f) { console.log('FEHL #' + f[0] + ': "' + f[1] + '"  soll ' + f[2] + '  ist ' + f[3]); });
console.log('Platz 1 richtig: ' + ok + '/' + FAELLE.length + ' (' + Math.round(ok / FAELLE.length * 100) + ' %)');
console.log('Unter den Vorschlägen: ' + top3 + '/' + FAELLE.length + ' (' + Math.round(top3 / FAELLE.length * 100) + ' %)');
console.log('Ohne Treffer richtig erkannt: ' + nOk + '/' + NICHTS.length);
console.log('ZackZentrale vorgeschlagen: ' + (zz ? 'JA – FEHLER' : 'nein'));
process.exitCode = (ok === FAELLE.length && nOk === NICHTS.length && !zz) ? 0 : 1;
