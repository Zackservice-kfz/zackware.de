/* ZackWare App-Finder: Suche läuft komplett im Browser, ohne Server und ohne Netz.
   Die Daten (window.ZWS_DATA) erzeugt rebuild.py aus apps.json, suche.json und den App-Seiten.
   Normalisieren und Wortstamm MÜSSEN zu rebuild.py (norm, stem) passen. © 2026 Michael Gieser – Osteel */
(function (root) {
'use strict';
var D = root.ZWS_DATA, STOP = {};
D.stop.forEach(function (w) { STOP[w] = 1; });

function norm(s) {
  s = String(s).toLowerCase().replace(/ä/g, 'ae').replace(/ö/g, 'oe').replace(/ü/g, 'ue').replace(/ß/g, 'ss');
  if (s.normalize) s = s.normalize('NFD').replace(/[\u0300-\u036f]/g, '');
  s = s.replace(/[\-'’.]/g, '').replace(/[^a-z0-9]+/g, ' ').trim();
  return s ? s.split(' ') : [];
}
function stem(w) {
  if (w.length <= 5) return w;
  var suf = ['ungen', 'innen', 'en', 'er', 'es', 'em', 'e', 'n', 's'];
  for (var i = 0; i < suf.length; i++) {
    var x = suf[i];
    if (w.length - x.length >= 4 && w.slice(-x.length) === x) return x === 'ungen' ? w.slice(0, -5) + 'ung' : w.slice(0, -x.length);
  }
  return w;
}
function tokens(text) {
  var out = [];
  norm(text).forEach(function (w) { if (w.length >= 2 && !STOP[w]) out.push(stem(w)); });
  return out;
}
// Tippfehler: Damerau-Levenshtein mit Abbruch über Grenze
function dist(a, b, max) {
  var la = a.length, lb = b.length;
  if (Math.abs(la - lb) > max) return max + 1;
  var prev2 = null, prev = [], cur, i, j;
  for (j = 0; j <= lb; j++) prev[j] = j;
  for (i = 1; i <= la; i++) {
    cur = [i]; var best = i;
    for (j = 1; j <= lb; j++) {
      var c = a[i - 1] === b[j - 1] ? 0 : 1;
      var v = Math.min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + c);
      if (prev2 && i > 1 && j > 1 && a[i - 1] === b[j - 2] && a[i - 2] === b[j - 1]) v = Math.min(v, prev2[j - 2] + 1);
      cur[j] = v; if (v < best) best = v;
    }
    if (best > max) return max + 1;
    prev2 = prev; prev = cur;
  }
  return prev[lb];
}
var TERMS = D.terms, KEYS = Object.keys(TERMS), NA = D.apps.length;
var IDF = {};
// Seltenheit: Wörter, die bei vielen Apps fest eingetragen sind, zählen weniger (nur Einträge ab „auch“ zählen mit)
KEYS.forEach(function (t) { var p = TERMS[t], df = 0; for (var i = 1; i < p.length; i += 3) if (p[i] >= 2) df++; IDF[t] = 1 / (1 + Math.log(Math.max(1, df))); });

// Welche Index-Wörter passen zu einem Wort aus der Anfrage? -> [[term, faktor], ...]
function matchToken(q) {
  var hits = {}, exact = false;
  if (TERMS[q]) { hits[q] = 1; exact = true; }
  if (q.length >= 4) {
    for (var k = 0; k < KEYS.length; k++) {
      var t = KEYS[k];
      if (t === q) continue;
      var tl = t.length;
      // Wort steckt im Anfragewort (Winterdienst|nachweis, Kfz|werkstatt)
      if (tl >= 4 && tl < q.length && q.indexOf(t) > -1) hits[t] = Math.max(hits[t] || 0, 0.8);
      else if (tl === 3 && q.indexOf(t) === 0) hits[t] = Math.max(hits[t] || 0, 0.7);
      // Anfang eines Index-Wortes (abgekürzt getippt) – nur, wenn das Wort selbst unbekannt ist
      else if (!exact && q.length >= 5 && tl > q.length && t.indexOf(q) === 0 && q.length / tl >= 0.6) hits[t] = Math.max(hits[t] || 0, 0.85 * q.length / tl);
    }
  }
  // Tippfehler nur, wenn nichts genau passt
  if (!exact && q.length >= 5) {
    var mx = q.length >= 9 ? 2 : 1;
    for (var m = 0; m < KEYS.length; m++) {
      var u = KEYS[m];
      if (u.length < 4 || hits[u]) continue;
      var d = dist(q, u, mx);
      if (d <= mx) hits[u] = Math.max(hits[u] || 0, d === 1 ? 0.75 : 0.6);
    }
  }
  // kürzere Treffer, die in einem längeren Treffer stecken, fallen weg (Haus in Hausmeister)
  var list = Object.keys(hits);
  return list.filter(function (t) {
    return !list.some(function (u) { return u !== t && u.length > t.length && u.indexOf(t) > -1 && hits[u] >= 0.75; });
  }).map(function (t) { return [t, hits[t]]; });
}

function search(text, opt) {
  opt = opt || {};
  var raw = tokens(text), qs = [], score = [], why = [], seen = {};
  // zwei getrennte Wörter, die zusammen ein Stichwort sind („PC Werkstatt“, „E Rechnung“)
  for (var z = 0; z < raw.length; z++) {
    var two = z + 1 < raw.length ? stem(raw[z] + raw[z + 1]) : '';
    if (two && TERMS[two]) { qs.push(two); z++; } else qs.push(raw[z]);
  }
  for (var a = 0; a < NA; a++) { score[a] = 0; why[a] = {}; }
  var matchedTerms = {};
  qs.forEach(function (q) {
    if (seen[q]) return; seen[q] = 1;
    var best = {}, lab = {};
    matchToken(q).forEach(function (h) {
      var t = h[0], f = h[1], p = TERMS[t];
      matchedTerms[t] = 1;
      for (var i = 0; i < p.length; i += 3) {
        var v = p[i + 1] * IDF[t] * f;
        if (!best[p[i]] || v > best[p[i]]) { best[p[i]] = v; lab[p[i]] = p[i + 2]; }
      }
    });
    Object.keys(best).forEach(function (ai) {
      score[ai] += best[ai];
      var l = D.labels[lab[ai]]; why[ai][l] = (why[ai][l] || 0) + best[ai];
    });
  });
  // Wortgruppen (z. B. „Freiwillige Feuerwehr“): zählen, wenn alle Teile vorkommen
  D.phrases.forEach(function (ph) {
    if (ph[0].every(function (t) { return matchedTerms[t]; })) {
      score[ph[1]] += ph[2]; var l = D.labels[ph[3]]; why[ph[1]][l] = (why[ph[1]][l] || 0) + ph[2];
    }
  });
  var res = [];
  for (var b = 0; b < NA; b++) if (score[b] > 0) res.push({ i: b, s: score[b] });
  res.sort(function (x, y) { return y.s - x.s; });
  var top = res.length ? res[0].s : 0, min = D.cfg.min, max = opt.max || D.cfg.max;
  var out = res.filter(function (r, k) { return k === 0 ? r.s >= min : r.s >= Math.max(min, top * D.cfg.rel); }).slice(0, max);
  var list = out.map(function (r) {
    var app = D.apps[r.i], w = why[r.i];
    var reasons = Object.keys(w).sort(function (x, y) { return w[y] - w[x]; }).slice(0, 4);
    return { slug: app.s, name: app.n, score: Math.round(r.s * 10) / 10, sicher: r.s >= D.cfg.sure, reasons: reasons, app: app };
  });
  // nur allgemeine Wörter erkannt (z. B. „Rechnung“): nachfragen statt raten
  list.vage = !list.length && top >= D.cfg.vage;
  return list;
}
root.ZWS = { search: search, tokens: tokens, norm: norm, stem: stem, data: D };

// ---------------- Oberfläche ----------------
if (typeof document === 'undefined') return;
var d = document;
function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
var SVG = function (p) { return '<svg viewBox="0 0 24 24" class="i" aria-hidden="true">' + p + '</svg>'; };
var IC = { arrow: '<path d="M5 12h14M13 6l6 6-6 6"/>', play: '<path d="M8 5.5v13l10.5-6.5z"/>', x: '<path d="M6 6l12 12M18 6L6 18"/>', wa: '<path d="M4 20l1.3-4A8 8 0 1 1 8 18.7z"/>', mail: '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 7l9 6 9-6"/>' };
var BEISPIELE = ['Hausmeisterdienst mit Winterdienst und Rechnungen', 'Ich habe eine kleine Autowerkstatt', 'Nebenkostenabrechnung für meine Mieter', 'Mitglieder und Beiträge für unseren Sportverein', 'Mutter zu Hause pflegen, Pflegekasse', 'DGUV V3 Prüfung mit Plaketten'];

function list(el, pre, text) {
  var t = text.trim();
  if (t.length < 3) { el.innerHTML = ''; el.className = 'zs-res'; return; }
  var r = search(t);
  if (!r.length && r.vage) {
    el.className = 'zs-res leer';
    el.innerHTML = '<div class="zs-none"><b>Das brauchen viele – erzähl mir etwas mehr.</b><p>Was für ein Betrieb, Verein oder Haushalt bist du? Zum Beispiel „Malerbetrieb mit 3 Leuten“, „Sportverein“ oder „Ich vermiete zwei Wohnungen“.</p></div>';
    return;
  }
  if (!r.length) {
    el.className = 'zs-res leer';
    el.innerHTML = '<div class="zs-none"><b>Dazu habe ich noch keine passende App gefunden.</b><p>Beschreib es gern mit anderen Worten – oder schreib mir direkt. Oft gibt es die Lösung schon, sonst baue ich sie.</p>'
      + '<p class="zs-kon">' + SVG(IC.wa) + ' WhatsApp @zacksoftware <span>·</span> <a href="mailto:service@zackware.de">' + SVG(IC.mail) + ' service@zackware.de</a></p></div>';
    return;
  }
  el.className = 'zs-res';
  var h = '<p class="zs-h">' + (r[0].sicher ? (r.length === 1 ? 'Das passt zu dir:' : 'Das passt zu dir:') : 'Vielleicht passt das:') + '</p>';
  r.forEach(function (x, k) {
    var a = x.app;
    h += '<article class="zs-card' + (k === 0 && x.sicher ? ' top' : '') + '" style="--c:' + a.c + '">'
      + '<img src="' + pre + 'img/' + a.s + '-icon.png" alt="" width="48" height="48">'
      + '<div class="zs-t"><h3>' + esc(a.n) + (k === 0 && x.sicher ? ' <span class="zs-best">Beste Wahl</span>' : '') + '</h3><p class="zs-tag">' + esc(a.t) + '</p>'
      + '<p class="zs-why"><b>Passt, weil:</b> ' + x.reasons.map(esc).join(' · ') + '</p>'
      + (a.f ? '<p class="zs-fuer">Für ' + esc(a.f) + '</p>' : '') + '</div>'
      + '<div class="zs-a"><span class="price">' + esc(a.p) + '</span>'
      + '<a class="btn sm" href="' + pre + 'apps/' + a.s + '.html">Zur App ' + SVG(IC.arrow) + '</a>'
      + (a.d ? '<a class="btn sm lt" href="' + pre + a.d + '" target="_blank" rel="noopener">' + SVG(IC.play) + ' Demo</a>' : '') + '</div></article>';
  });
  h += '<p class="zs-foot">Nicht das Richtige? Schreib mir: WhatsApp @zacksoftware · <a href="mailto:service@zackware.de">service@zackware.de</a></p>';
  el.innerHTML = h;
}

function widget(host, pre, big) {
  host.innerHTML = '<form class="zs-form" role="search"><label class="zs-l" for="zs-q' + (big ? 'i' : 'm') + '">Beschreib in deinen Worten, was du brauchst</label>'
    + '<div class="zs-in"><textarea id="zs-q' + (big ? 'i' : 'm') + '" rows="' + (big ? 3 : 2) + '" placeholder="z. B. Ich habe einen Hausmeisterdienst und brauche Rechnungen und Winterdienst-Nachweise" autocomplete="off" spellcheck="true"></textarea>'
    + '<button class="btn" type="submit">App finden ' + SVG(IC.arrow) + '</button></div>'
    + '<div class="zs-bsp"><span>Beispiele:</span>' + BEISPIELE.map(function (b) { return '<button type="button">' + esc(b) + '</button>'; }).join('') + '</div></form>'
    + '<div class="zs-res" aria-live="polite"></div>';
  var f = host.querySelector('form'), q = host.querySelector('textarea'), out = host.querySelector('.zs-res'), tm;
  function go() { list(out, pre, q.value); }
  q.addEventListener('input', function () { clearTimeout(tm); tm = setTimeout(go, 220); });
  q.addEventListener('keydown', function (e) { if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); go(); } });
  f.addEventListener('submit', function (e) { e.preventDefault(); go(); });
  [].forEach.call(host.querySelectorAll('.zs-bsp button'), function (b) { b.onclick = function () { q.value = b.textContent; go(); q.focus(); }; });
  q.zsGo = go;
  return q;
}

var dlg, lastFocus;
function open(pre, text) {
  if (!dlg) {
    dlg = d.createElement('div'); dlg.className = 'zs-ov'; dlg.hidden = true;
    dlg.innerHTML = '<div class="zs-pad" role="dialog" aria-modal="true" aria-labelledby="zs-ti"><button type="button" class="zs-x" aria-label="Schließen">' + SVG(IC.x) + '</button>'
      + '<span class="over">App-Finder</span><h2 id="zs-ti">Welche App passt zu dir?</h2><p class="hand">Schreib einfach los – wie du es einem Kollegen erzählen würdest.</p><div class="zs-w"></div></div>';
    d.body.appendChild(dlg);
    widget(dlg.querySelector('.zs-w'), pre, false);
    dlg.addEventListener('click', function (e) { if (e.target === dlg) close(); });
    dlg.querySelector('.zs-x').onclick = close;
    d.addEventListener('keydown', function (e) {
      if (dlg.hidden) return;
      if (e.key === 'Escape') close();
      if (e.key === 'Tab') { // Fokus bleibt im Fenster
        var f = [].filter.call(dlg.querySelectorAll('button,textarea,a[href]'), function (x) { return x.offsetParent; });
        if (!f.length) return; var a = f[0], z = f[f.length - 1];
        if (e.shiftKey && d.activeElement === a) { e.preventDefault(); z.focus(); } else if (!e.shiftKey && d.activeElement === z) { e.preventDefault(); a.focus(); }
      }
    });
  }
  lastFocus = d.activeElement; dlg.hidden = false; d.documentElement.classList.add('zs-lock'); d.body.classList.remove('open');
  var ta = dlg.querySelector('textarea');
  if (text) { ta.value = text; ta.zsGo(); }
  setTimeout(function () { ta.focus(); }, 30);
}
function close() { dlg.hidden = true; d.documentElement.classList.remove('zs-lock'); if (lastFocus && lastFocus.focus) lastFocus.focus(); }
root.ZWS.open = open;
function init() {
  [].forEach.call(d.querySelectorAll('[data-zs-inline]'), function (h) { widget(h, h.getAttribute('data-zs-inline'), true); });
  // großes Suchfeld auf der Startseite: Ergebnis im Fenster
  [].forEach.call(d.querySelectorAll('[data-zs-hero]'), function (f) {
    var i = f.querySelector('input');
    f.addEventListener('submit', function (e) { e.preventDefault(); open('', i.value.trim()); });
    [].forEach.call(f.querySelectorAll('.zs-hchips button'), function (b) { b.onclick = function () { i.value = b.textContent; open('', b.textContent); }; });
  });
}
if (d.readyState === 'loading') d.addEventListener('DOMContentLoaded', init); else init();
})(typeof window !== 'undefined' ? window : globalThis);
