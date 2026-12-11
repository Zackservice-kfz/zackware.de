<?php
/* Bestellformular von zackware.de -> Mail an service@zackware.de
   Liegt auf dem STRATO-Webspace im Ordner /bestellung, erreichbar als https://zackware.net/senden.php. Speichert nichts außer einer kurzen Sperrliste gegen Spam.
   © 2026 Michael Gieser – Osteel */
date_default_timezone_set('Europe/Berlin');
$TO = 'service@zackware.de';
$ALLOWED = ['https://zackware.de', 'https://www.zackware.de'];

$origin = $_SERVER['HTTP_ORIGIN'] ?? '';
if (in_array($origin, $ALLOWED, true)) { header('Access-Control-Allow-Origin: ' . $origin); header('Vary: Origin'); }
header('Access-Control-Allow-Methods: POST, OPTIONS');
header('Access-Control-Allow-Headers: Content-Type');
header('Content-Type: application/json; charset=utf-8');
header('X-Content-Type-Options: nosniff');
if (($_SERVER['REQUEST_METHOD'] ?? '') === 'OPTIONS') exit;

function out($ok, $msg) { echo json_encode(['ok' => $ok, 'msg' => $msg], JSON_UNESCAPED_UNICODE); exit; }
function clean($s, $n = 200) { $s = str_replace(["\r", "\0"], '', (string)$s); $s = preg_replace('/[\x01-\x08\x0B\x0C\x0E-\x1F\x7F]/u', '', $s); return mb_substr(trim($s), 0, $n); }
function line($s, $n = 120) { return clean(str_replace("\n", ' ', (string)$s), $n); }

if (($_SERVER['REQUEST_METHOD'] ?? '') !== 'POST') out(false, 'Bitte das Formular auf zackware.de benutzen.');
if ($origin !== '' && !in_array($origin, $ALLOWED, true)) out(false, 'Nicht erlaubt.');
$raw = file_get_contents('php://input');
if (strlen($raw) > 20000) out(false, 'Zu viele Daten.');
$d = json_decode($raw, true);
if (!is_array($d)) out(false, 'Die Daten sind nicht angekommen. Bitte noch einmal senden.');

// Spam-Schutz: unsichtbares Feld, Mindestzeit, höchstens 5 Bestellungen je Stunde und Adresse
if (!empty($d['website'])) out(true, 'ok');
if ((int)($d['t'] ?? 0) < 4) out(false, 'Das ging sehr schnell – bitte noch einmal auf Senden klicken.');
$ipf = sys_get_temp_dir() . '/zw_best_' . hash('sha256', ($_SERVER['REMOTE_ADDR'] ?? '') . 'zackware');
$hits = array_filter(explode(',', @file_get_contents($ipf) ?: ''), fn($t) => $t && (int)$t > time() - 3600);
if (count($hits) >= 5) out(false, 'Es wurden schon mehrere Bestellungen geschickt. Bitte später noch einmal oder per WhatsApp @zacksoftware.');

$mode  = ($d['mode'] ?? '') === 'kaufen' ? 'kaufen' : 'testen';
$name  = line($d['name'] ?? '', 80);
$firma = line($d['firma'] ?? '', 120);
$mail  = line($d['email'] ?? '', 120);
$ort   = line($d['ort'] ?? '', 120);
$msg   = clean($d['nachricht'] ?? '', 3000);
$apps  = array_slice(array_values(array_filter(array_map(fn($a) => line($a, 60), (array)($d['apps'] ?? [])))), 0, 40);
$geraet = array_slice(array_map(fn($a) => line($a, 40), (array)($d['geraet'] ?? [])), 0, 5);
$stick = !empty($d['stick']);
$upd   = !empty($d['update']);
$summe = line($d['summe'] ?? '', 30);

if ($name === '') out(false, 'Bitte deinen Namen eintragen.');
if (!filter_var($mail, FILTER_VALIDATE_EMAIL)) out(false, 'Bitte eine gültige E-Mail-Adresse eintragen.');
if (!$apps) out(false, 'Bitte mindestens eine App auswählen.');
if (empty($d['dsgvo'])) out(false, 'Bitte der Datenschutzerklärung zustimmen.');

$was = $mode === 'kaufen' ? 'Bestellung' : 'Testversion';
$subject = "[$was] " . implode(', ', $apps) . " – $name";
$body = ($mode === 'kaufen' ? "Neue Bestellanfrage über zackware.de" : "Neue Anfrage für eine Testversion über zackware.de") . "\n"
  . str_repeat('=', 48) . "\n\n"
  . "Wunsch:   " . ($mode === 'kaufen' ? 'Kaufen (Kauflizenz)' : 'Kostenlos testen (14 Tage)') . "\n"
  . "Apps:     " . implode(', ', $apps) . "\n"
  . ($mode === 'kaufen' ? "Summe:    $summe (einmalig, laut Webseite)\nLieferung: Download per E-Mail" . ($stick ? " + USB-Stick per Post" : '') . "\nUpdate-Paket: " . ($upd ? 'ja, gewünscht' : 'nein') . "\n"
                        : ($geraet ? "Geräte:   " . implode(', ', $geraet) . "\n" : ''))
  . "\nName:     $name\n" . ($firma ? "Firma:    $firma\n" : '') . "E-Mail:   $mail\n" . ($ort ? "Ort:      $ort\n" : '')
  . ($msg ? "\nNachricht:\n$msg\n" : '')
  . "\n" . str_repeat('-', 48) . "\nGesendet am " . date('d.m.Y') . ' um ' . date('H:i') . " Uhr. Antworten geht direkt an $mail.\n";

$fromName = '=?UTF-8?B?' . base64_encode(preg_replace('/[<>"]/', '', $name) . ' über zackware.de') . '?=';
$headers = "From: $fromName <$TO>\r\n"
  . "Reply-To: $mail\r\n"
  . "MIME-Version: 1.0\r\nContent-Type: text/plain; charset=UTF-8\r\nContent-Transfer-Encoding: 8bit\r\n"
  . "X-Mailer: zackware-bestellformular";
$ok = @mail($TO, '=?UTF-8?B?' . base64_encode($subject) . '?=', $body, $headers, '-f' . $TO);
if (!$ok) out(false, 'Die Mail konnte gerade nicht verschickt werden. Bitte schreib mir an service@zackware.de oder per WhatsApp @zacksoftware.');
$hits[] = time(); @file_put_contents($ipf, implode(',', $hits));
out(true, 'ok');
