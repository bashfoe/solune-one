# Review nach apple-design

Gegenstand: die gebaute Seite, geprüft an den Screenshots in `docs/screenshots/` (Chrome, 1440×900
und 390×844) und am Code. Für eine Webseite gelten die Prinzipien und Grundlagen der HIG
(Barrierefreiheit, Farbe, Typografie, Layout, Bewegung), nicht die Plattform-Konventionen für Apps.

**Gesamturteil: Good.** These der Seite: ein Objekt, eine Einstellung – das Produkt bleibt im Bild und
wird vor den Augen vom Kopfhörer zum Stereo-Lautsprecher. Alles andere bleibt hell und ruhig.

## Behoben

| # | Stufe | Was | Regel | Änderung |
|---|---|---|---|---|
| 1 | Critical | Text in „The Turn“ wurde beim Wechsel hell → dunkel grau auf grau | `accessibility.md`: Text bis 17 pt braucht 4,5:1 | Text wechselt die Farbe an dem Punkt, an dem der Hintergrund die mittlere Helligkeit kreuzt; dadurch durchgehend mindestens 4,5:1 |
| 2 | Critical | Am Handy waren die Ohrmuscheln in S1–S3 und die oberste Schicht in S5 angeschnitten | `layout.md`: gleicher Inhalt in jeder Größe | Kameraabstand in allen Szenen vergrößert, Produkt liegt jetzt in den mittleren 45 % |
| 3 | High | Hero-Produkt saß 200 px rechts der Mitte | eigenes Urteil (Craft) | von Hand zentriert |
| 4 | High | Karten- und Schritttexte liefen in Solo, Turn und Hero unter das Produkt | `typography.md`: Text muss gut lesbar bleiben | Textspalte endet vor dem Produktbereich (26 % der Breite) |
| 5 | High | Notizen im Room-Abschnitt standen direkt auf dem hellen Tisch (grauer Text etwa 2,7:1) | `accessibility.md`: 4,5:1 | dunkle Unterlage hinter jeder Notiz, Text in heller Hauptfarbe |
| 6 | Medium | Kachel „Switch“: Produktbild lag unter dem Text | eigenes Urteil | Bild in die rechte Kachelhälfte gelegt |
| 7 | Medium | Marigold als Textfarbe auf Hell hätte 1,9:1 | `color.md` / `accessibility.md` | auf Hell nur das dunklere `#8A5A00` (5,4:1), Marigold selbst nur auf Dunkel (9,3:1) |
| 8 | Medium | Bewegung ohne Ausweg | `motion.md`: „Make motion optional.“ | Mit Reduced Motion: keine Bildfolgen, kein Anheften, Standbilder, aller Text sichtbar; „The Turn“ als zwei Bilder |
| 9 | Low | Ringe über dem Room-Bild als reine Dekoration | `motion.md`: „Add motion purposefully“ | entfernt |
| 10 | Low | Fehlendes Favicon (404 in der Konsole) | – | eingebettetes Icon |

| 11 | High | Das Produkt scrollte am Ende jedes Abschnitts weg und erschien im nächsten neu, mit Sprung in Größe und Position | `motion.md`: Bewegung soll nachvollziehbar sein und nicht desorientieren | Hero, Solo, The Turn und Room liegen auf einer angehefteten Bühne mit einer durchgehenden Bildfolge; die Abschnitte sind nur noch Text-Overlays |

## Geprüft und in Ordnung

- Kontraste gerechnet: Text `#1D1D1F` auf `#F5F5F7` 15,5:1 · Sekundärtext `#6E6E73` 4,7:1 · hell auf
  dunkel 18,1:1.
- Kleinste Schrift 12,75 px (Etikett „Concept“), Fließtext 17 px.
- Eine `h1`, je Abschnitt eine `h2`, Karten als `h3`. Alt-Texte an allen Standbildern, Bildfolgen
  sind für Screenreader ausgeblendet. Ausgeblendete Textschritte sind per `inert` nicht erreichbar.
- Sichtbarer Fokusring, Sprunglink „Skip to content“.
- Kein waagerechtes Scrollen bei 390 px, keine Konsolenfehler.
- Erstes Laden: 1,2 MB, davon zwei Bildfolgen (Hero, Solo). Die übrigen drei laden erst, wenn man
  sich nähert.

## Offen

| Stufe | Was |
|---|---|
| Medium | Navigationslinks am Handy sind rund 30×47 px groß. Über dem Minimum (28), unter dem Richtwert (44) |
| Medium | Textvergrößerung auf 200 % nicht getestet; die angehefteten Textspalten könnten dann überlaufen |
| Medium | Nur in Chrome geprüft. Safari (iPhone) und Firefox fehlen, ebenso ein echtes Gerät |
| Low | Tastatur-Durchgang und Screenreader nicht von Hand geprüft |
| Low | Hero-Produkt wird am Desktop leicht hochskaliert (Bildfolge 1280 px breit) und wirkt weich |

## Nachtrag 08.12.2026: Referenzdesign und Inside

- Blocking-Modell an `assets/reference/` angeglichen (runde Schalen, Gelenkknöpfe, gewölbtes Gitter mit Marigold-Ring, Bügel als Standfuß vorn unten, Referenzfarben).
- Inside am Desktop: waagrechte Explosion, sechs Karten mit Linie am Teil; Positionen kommen aus Blender (`src/s5-anchors.json`). Geprüft bei 1440×900.
- Inside am Handy: eigene senkrechte Bildfolge `s5m`, Karten nacheinander unter dem Bild.
- Bento: Konzeptbilder in den Kacheln Drivers, Colours, Materials; am Handy stehen die Farbmuster untereinander, damit das Bild keinen Text verdeckt.
- Offen: Kartenlage bei anderen Fensterbreiten als 1440 nicht einzeln geprüft; Kachel „Colours“ zeigt nur Chalk, Graphite gibt es nicht als Bild.

## Nachtrag: Room-Modus und Kollisionsprüfung

- Fold neu: Bügel schwenkt hinten herum unter die Muscheln und liegt flach als Basis (Vorbild `14_room_mode_studio`), drei Füße, Kontaktschatten vom Lichtkegel.
- `blender -b --factory-startup -P blender/build_scenes.py -- --check` prüft alle 529 Bilder der Fahrt: Bügel, linke Muschel, rechte Muschel, Tisch mit Requisiten gegeneinander. Ergebnis: keine Durchdringung. Gegenprobe mit zu kleinem Gelenkabstand schlägt an.
- Nicht geprüft: Teile innerhalb einer Muschel gegeneinander (sie stecken bauartbedingt ineinander) und die Inside-Szenen.

## Nachtrag: letzte Runde vor der Videogenerierung

- Bügel ausziehbar (Slider-Beine), fährt vor dem Klappen in 0,5 s ein; Room: Muscheln mittig auf der Basis.
- Zapfen entfernt; je Muschel eine schlanke Gelenkgabel, die die Muschel seitlich hält und mit ihr dreht.
- Füße sind flache, bündige Gummipads an der hinteren Bügelkante.
- Kamera in allen Abschnitten etwas weiter weg; `--check` misst zusätzlich den handy-sicheren Bereich (mittlere 45 % der Bildbreite). Kleinster Rand: 4,5 % der Bildbreite.
- Drehung festgelegt: 90° je Muschel.
