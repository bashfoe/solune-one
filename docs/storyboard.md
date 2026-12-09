# Solune One – Storyboard

Konzept-Website für ein ausgedachtes Produkt. Website-Sprache: Englisch.
Design concept. Not a real product.

## 0. Grundlagen

### Produkt (frei erfunden)

**Solune One** – Over-Ear-Kopfhörer, der zum Tischlautsprecher wird. Zwei Modi: **Solo** und **Room**.

Eigenes Aussehen, bewusst ohne Vorbild:

- **Ohrmuscheln:** zwei flache, runde Scheiben („Monde“), außen matte Keramik-Optik, ohne Logo.
- **Außenseite:** jede Ohrmuschel trägt außen ein **Lautsprechergitter** aus Aluminium mit feiner
  Lochung und einem dünnen **Marigold-Ring** am Rand. Innen sitzen Polster und der Solo-Treiber.
  Das ist das Signatur-Element der Seite: *zwei Gitter nach vorn heißt Room* – und Stereo.
- **Bügel:** ein einziges flaches Band mit gestricktem Polster, an zwei sichtbaren runden Gelenken.
- **Mechanik auf der Seite:** nur drei einfache Bewegungen – *drehen, klappen, abstellen*.
  Keine Schnitte durch Gelenke, keine Schrauben, keine Maße der Mechanik.

### Farben und Typo

| Rolle | Wert | Einsatz |
|---|---|---|
| Surface hell | `#F5F5F7` | Solo-Kapitel, Bento, Footer |
| Surface dunkel | `#0B0B0D` | nur Verwandlung und Room |
| Text | `#1D1D1F` / `#F5F5F7` | 15,5:1 bzw. 18,1:1 auf der jeweiligen Fläche |
| Text sekundär | `#6E6E73` / `#A1A1A6` | 4,7:1 auf hell, 7,6:1 auf dunkel |
| Marigold | `#F2A20C` | Ring am Gitter, Fortschrittspunkt, Eyebrow und Fokusring auf dunkel (9,3:1 auf dunkel; auf hell nur 1,9:1, dort nie als Text) |
| Marigold auf hell | `#8A5A00` | als Textfarbe auf `#F5F5F7` (5,4:1) |

- Display: eine eng gesetzte Grotesk in sehr großem Grad (Hero bis 28vw), Gewicht 600.
- Text: System-Stack (`-apple-system, "SF Pro Text", Inter, sans-serif`), 17 px Basis, mindestens 12 px.
- Die Seite ist hell. Dunkel ist die Ausnahme und gehört allein dem Room-Modus.

### Bewegungsregeln (gelten für alle Abschnitte)

- **Gedämpftes Scrollen** (Lenis, lerp ≈ 0,1). Kein Einrasten, kein Festhalten, Scrollbalken bleibt echt.
- **Alles ist umkehrbar:** rückwärts scrollen spielt jede Szene rückwärts.
- Nur `transform` und `opacity`. Scroll-Bewegung ohne Überschwingen (ease-out), Federn nur bei Zeigern.
- **Video-Szenen** = Bildfolge auf `<canvas>`, Bild = Scroll-Fortschritt. 24 Bilder je Sekunde Vorlage.
- **Reduced Motion:** keine Bildfolgen laden, keine Pins. Jede Szene zeigt ihr Endbild als Standbild,
  Texte stehen sofort da. Die Verwandlung wird zu zwei Bildern nebeneinander: Solo → Room.
- **Handy (390):** eigene Komposition je Abschnitt, siehe dort. Es gibt nur **eine** Bildfolge im
  Querformat. Das Produkt bleibt in jeder Szene im **handy-sicheren Bereich**: den mittleren 45 % der
  Bildbreite bei voller Höhe (bei 1920×1080 also x 528–1392). Fürs Handy wird auf diesen Bereich
  zugeschnitten; die Bühne steht oben (56 % der Höhe), der Text darunter.
- **Blocking:** Die Platzhalter kommen aus Blender (`blender/build_scenes.py`). Proportionen, Farben und
  Details folgen den Konzeptbildern in `assets/reference/`: runde, bauchige Schalen in Cremeweiß,
  Strickpolster in Marigold-Orange, gewölbtes Aluminium-Gitter mit Marigold-Ring, breiter Aluminium-Bügel
  mit Stofffutter, ein Gelenkknopf je Seite.
- **Standbilder:** Wo ein Standbild passt (Bento-Kacheln, Inside in der ruhigen Fassung), stehen die
  Konzeptbilder aus `assets/reference/` als Platzhalter (als WebP in `public/reference/`).

### Eine Bühne für Hero, Solo, The Turn und Room

- S1–S4 liegen auf **einer** angehefteten Bühne mit **einem** Canvas und **einer** durchgehenden
  Bildfolge. Das Produkt verlässt nie das Bild. Die vier Abschnitte sind nur Text-Overlays, die über
  dem Bild ein- und ausblenden.
- In Blender ist das **eine Kamerafahrt** von 22 s ohne Schnitt: 0–5 s Hero, 5–9 s Solo, 9–17 s
  The Turn, 17–22 s Room. An jeder Grenze ist das letzte Bild des einen Teils das erste des nächsten.
- Der Wechsel hell → dunkel ist ein Farbübergang der Bühne selbst (Sekunde 10–12 der Fahrt); die
  Bildfolge hat dafür einen transparenten Hintergrund.
- **S5 „Inside“ ist ein bewusster Schnitt:** neues Kapitel, heller Hintergrund, eigene Bildfolge.

### Benannte Effekte

| Name | Was er tut |
|---|---|
| **Backdrop Type** | Riesiges Wort liegt hinter dem Produkt, Produkt verdeckt Teile davon |
| **Scrub Sequence** | Bildfolge auf Canvas, an den Scroll-Fortschritt gebunden |
| **Pinned Scene** | Abschnitt bleibt stehen, Inhalte laufen in Teilbereichen von 0→1 |
| **Card Relay** | Textkarten lösen sich nacheinander ab, immer nur eine lesbar |
| **Theme Morph** | Hintergrund und Textfarbe wechseln hell ↔ dunkel, an den Scroll gebunden |
| **Line Wipe** | Überschrift wird zeilenweise per `clip-path` aufgedeckt |
| **Ambient Float** | Produkt schwebt langsam (8 px, 6 s), damit die Seite im Stand nicht tot wirkt |
| **Drift Apart** | Bauteile schweben auseinander, Karten docken an |
| **Bento Rise** | Kacheln steigen gestaffelt auf, jede mit eigener kleiner Animation |

---

## 1. Hero

**Ziel:** In drei Sekunden klar machen, was es ist, und Ruhe ausstrahlen.

**Text (EN)**

- Backdrop: `SOLUNE`
- Eyebrow: `Solune One`
- Headline: `One for you. One for the room.`
- Sub: `Headphones that open into a speaker.`
- Link: `See it turn ↓` (springt zu Abschnitt 3, kein Kauf-Button)
- Nav: `Solune` · `Solo` · `Turn` · `Room` · `Inside` · `Specs` · rechts ein Etikett `Concept`

**Beim Scrollen:** Das Produkt steht frontal in der Mitte und schwebt leicht. Dahinter steht `SOLUNE`
über die volle Breite; die Ohrmuscheln verdecken das `O` und das `U`. Beim Scrollen wächst das Wort
leicht (Skalierung 1 → 1,08) und sinkt langsamer als das Produkt (0,6-fach), das Produkt schiebt sich
sanft nach vorn. Die Headline blendet bei 30 % aus.

**Effekte:** Backdrop Type, Ambient Float, Scrub Sequence (S1), Parallax.

**Scroll-Länge:** 120vh (Kapitel 1 der gemeinsamen Bühne).

**Handy:** Wort gestapelt in zwei Zeilen (`SOL` / `UNE`), Produkt darüber gelegt, Headline unter dem
Produkt statt daneben.

**Video-Szene S1 „Still“**

| | |
|---|---|
| Dauer | 5 s (120 Bilder) |
| Seitenverhältnis | 16:9, Handy: mittiger Zuschnitt |
| Kamera | Frontal auf Augenhöhe, sehr langsame Zufahrt (Brennweite gleich, Abstand −12 %), kein Schwenk |
| Produkt | Steht still. Nur das Licht wandert einmal von links nach rechts über Schalen und Gitterränder |
| Hintergrund | Nahtlos hell, weicher Bodenschatten |

---

## 2. Solo

**Ziel:** Den Kopfhörer als vollwertigen Kopfhörer zeigen: Komfort und Klang.

**Text (EN)**

- Eyebrow: `Solo`
- Headline: `Close the door without closing a door.`
- Karte 1 – `Weightless, nearly.` / `A knitted band spreads 286 grams so evenly you forget where it sits.`
- Karte 2 – `Quiet on demand.` / `Adaptive noise cancelling listens 200 times a second and steps in only as much as you need.`
- Karte 3 – `Tuned like a room.` / `40 mm drivers shaped for width, so music sits around you, not inside your head.`
- Karte 4 – `All week.` / `Up to 38 hours in Solo. Ten minutes of charge for four more.`

**Beim Scrollen:** Die Bühne bleibt stehen. Die Kamera fährt in einem Viertelkreis um das Produkt bis
zur Dreiviertelansicht. Links läuft der Card Relay: Jede Karte kommt von unten (24 px), steht, und
gibt an die nächste ab. Ein feiner Zeiger verbindet die aktive Karte mit ihrer Stelle am Produkt
(Band, Muschel, Treiber, Unterkante).

**Effekte:** Pinned Scene, Scrub Sequence (S2), Card Relay, Line Wipe für die Headline.

**Scroll-Länge:** 300vh.

**Handy:** Produkt steht in der oberen Bildhälfte, die Karten lösen sich in der unteren Hälfte ab.
Kein Zeiger.

**Video-Szene S2 „Quarter Orbit“**

| | |
|---|---|
| Dauer | 4 s (96 Bilder) |
| Seitenverhältnis | 16:9, Handy: mittiger Zuschnitt |
| Kamera | Schließt ohne Schnitt an S1 an: Bogen von frontal nach rechts, 0° → 55°, leichte Höhe (+8°), Abstand wächst leicht |
| Produkt | Dreht sich nicht. Die Polster federn bei Sekunde 2 einmal kaum sichtbar nach (Komfort-Andeutung) |
| Hintergrund | Hell, Schatten wandert mit |

---

## 3. The Turn – die Verwandlung (Höhepunkt)

**Ziel:** Der eine Moment, an den man sich erinnert. Die Hand am Scrollrad *ist* die Hand am Produkt.

**Text (EN)**

- Eyebrow: `The Turn`
- Schritt 1 (0–30 %): `Turn.` / `Both cups turn at the joint. The grilles come round to the front.`
- Schritt 2 (30–65 %): `Fold.` / `The band settles into a stand.`
- Schritt 3 (65–100 %): `Set it down.` / `Two grilles forward. That's stereo.`
- Randanzeige: `Solo ——— Room` als feine Fortschrittslinie, der Punkt wandert mit

**Beim Scrollen:** Längste angeheftete Szene der Seite.

| Fortschritt | Bild | Seite |
|---|---|---|
| 0–10 % | Produkt in Solo-Haltung, ruhig | Hintergrund hell, Wort `Turn.` deckt sich auf |
| 10–30 % | Beide Ohrmuscheln drehen am Gelenk, gegenläufig, bis die Außengitter nach vorn zeigen | **Theme Morph** beginnt: hell → dunkel |
| 30–65 % | Der Bügel schwenkt mit den Gelenkknöpfen nach hinten und unten, hinter den Muscheln vorbei, und legt sich flach unter beide Muscheln als Basis. Die Gitter bleiben frei | Hintergrund ist dunkel, `Fold.` |
| 65–90 % | Das Produkt senkt sich auf die Tischfläche, beide Gitter zeigen nach vorn: Stereo | `Set it down.`, Lichtkegel auf dem Tisch |
| 90–100 % | Stand. Ein weicher Licht-Puls geht einmal von den Gittern aus | Fortschrittspunkt erreicht `Room` |

Rückwärts scrollen spielt alles exakt rückwärts, auch den Farbwechsel.

**Effekte:** Pinned Scene, Scrub Sequence (S3), Theme Morph, Line Wipe je Schrittwort.

**Scroll-Länge:** 420vh.

**Handy:** Produkt füllt die Breite, Schrittwörter stehen groß unter dem Produkt, Fortschrittslinie
senkrecht am rechten Rand. Gleiche Bildfolge, mittig zugeschnitten.

**Video-Szene S3 „The Turn“**

| | |
|---|---|
| Dauer | 8 s (192 Bilder) |
| Seitenverhältnis | 16:9, Handy: mittiger Zuschnitt |
| Kamera | Schließt ohne Schnitt an S2 an (55° rechts, 8° hoch). 0–5,5 s: schwenkt langsam zurück auf 25° rechts und 10° Höhe, während sich das Produkt verwandelt. 5,5–8 s: sinkt mit dem Produkt auf Tischhöhe, endet leicht von oben (15°) |
| Produkt 0–2,5 s | Jede Muschel dreht 90° im Drehgelenk ihrer Gabel, gegenläufig: die Gitter wandern von seitlich nach vorne |
| Produkt 2,5–3,0 s | Der Bügel fährt an beiden Slidern ein: aus dem hohen Bogen wird ein flacher |
| Produkt 3,0–4,9 s | Bügel und Gabeln klappen 180° nach hinten und unten um die Muscheln, ohne sie zu berühren, bis der Bügel unter ihnen ist |
| Produkt 4,9–5,5 s | Bügel dreht an der Knopflinie um 90° flach, Bogen nach hinten: Basis mittig unter beiden Muscheln, Knöpfe an den vorderen Ecken, drei flache Gummipads nach unten. Die Gabeln halten die Muscheln von unten |
| Produkt 5,5–7,2 s | Ganzes Objekt senkt sich 1 Kopfhörerhöhe ab und setzt weich auf |
| Produkt 7,2–8 s | Stillstand, die Marigold-Ringe pulsieren einmal |
| Hintergrund | Wechsel hell → dunkel zwischen 1 s und 3 s, ab 5,5 s Tischfläche mit Spiegelung |

---

## 4. Room

**Ziel:** Vom Objekt zum Moment: Musik, die man teilt.

**Text (EN)**

- Eyebrow: `Room`
- Headline: `Now it's for everyone.`
- Sub: `Set it on a table and the evening has a soundtrack.`
- Notiz 1 – `Fills the table, not the building.` / `Tuned for conversation distance: clear at one metre, kind to the neighbours.`
- Notiz 2 – `Hands on.` / `Tap the top to pause. Turn either cup to change the volume.`
- Notiz 3 – `Pass it on.` / `Anyone nearby can queue the next song. No app required.`
- Schlusszeile: `Up to 14 hours in Room.`

**Beim Scrollen:** Die Kamera zieht vom Produkt zurück und gibt den Tisch frei: Gläser, eine Schale,
Hände am Rand – alles als ruhige Formen, keine Gesichter. Die Marigold-Ringe der Gitter pulsieren
Ringe aus (Ambient). Die drei Notizen sitzen als kleine Etiketten im Raum und erscheinen, wenn die
Kamera ihre Stelle freigibt. Danach folgt ein bewusster Schnitt zum hellen Kapitel „Inside“.

**Effekte:** Pinned Scene, Scrub Sequence (S4), Ambient-Ringe (CSS), Theme Morph (dunkel → hell).

**Scroll-Länge:** 260vh.

**Handy:** Bild oben, die drei Notizen darunter als waagerechte Reihe zum
Wischen (natives `scroll-snap`, die nächste Karte lugt hervor).

**Video-Szene S4 „Table“**

| | |
|---|---|
| Dauer | 5 s (120 Bilder) |
| Seitenverhältnis | 16:9, Handy: mittiger Zuschnitt |
| Kamera | Schließt ohne Schnitt an S3 an (25° rechts, 15° hoch): gleichmäßige Rückfahrt auf knapp das Doppelte des Abstands, dabei Anstieg auf 30° |
| Produkt | Steht still im Room-Modus. Die Marigold-Ringe pulsieren zweimal weich im Takt (Sekunde 1,5 und 3,5) |
| Umgebung | Tischfläche, 3–4 einfache Gegenstände, warmes Licht von einer Seite; ein Glas wird bei Sekunde 3 abgestellt |

---

## 5. Inside – Exploded View

**Ziel:** Zeigen, dass in der einfachen Form Substanz steckt. Ohne Konstruktionszeichnung.

**Text (EN)**

- Eyebrow: `Inside`
- Headline: `Simple outside. Considered inside.`
- Unterzeile: `Two drivers a side. One faces in, one faces out.`
- Sechs Karten, von außen nach innen:
  - `Speaker grille` / `Perforated aluminium, marigold rim. One on each cup, so Room plays in stereo.`
  - `Room driver` / `Faces out. Fills the table.`
  - `Battery` / `One in each cup, so nothing pulls to one side.`
  - `Shell` / `Carries the joint. Everything else clicks into it.`
  - `Solo driver` / `Faces in. Tuned for one listener.`
  - `Cushion` / `Marigold knit. Lifts off by hand, a fresh one clicks on.`
- Fußnote: `Illustrative layout. Not a technical drawing.`

**Beim Scrollen (Desktop):** Eine Ohrmuschel steht wie getragen im Bild, ihre Achse liegt waagrecht, ein
Stück Bügel mit Gelenkknopf bleibt als Anker an der Schale. Die Kamera schaut schräg von vorn, sodass
Gitter und Marigold-Ring zu sehen sind (Vorbild `assets/reference/04_exploded_cup.png`). Mit dem Scroll
lösen sich sechs Teile nacheinander entlang der Achse, das äußerste zuerst: Gitter (Aluminium,
Marigold-Ring) → Treiber Room → Akku → Schale → Treiber Solo → Polster (Marigold). Sobald ein Teil
seinen Platz erreicht, erscheint seine Karte über oder unter dem Teil, mit feiner Linie zum Teil. Die
Teile bleiben auseinander.

**Effekte:** Pinned Scene, Scrub Sequence (S5), Drift Apart, Karten mit Linie am Teil.

**Scroll-Länge:** 420vh.

**Handy (Hochformat):** Eigene Bildfolge `s5m`: dieselben Teile entlang der senkrechten Achse, Polster
oben. Die Karten lösen sich unter dem Bild ab, eine nach der anderen, ohne Linien.

**Video-Szene S5 „Drift Apart“**

| | |
|---|---|
| Dauer | 6 s (144 Bilder) |
| Seitenverhältnis | 16:9. Desktop waagrecht (`s5`), Handy senkrecht (`s5m`, mittiger Zuschnitt) |
| Kamera | `s5`: fest, 50° seitlich zur Front (40° zur Achse), 4° hoch, lange Brennweite. `s5m`: Dreiviertelansicht 35°, langsame Drehung um 10° |
| Produkt 0,3–4,3 s | Sechs Teile lösen sich nacheinander (je 0,5 s versetzt, 1,5 s Weg), das Gitter zuerst |
| Produkt 4,3–6 s | Stillstand, alle Teile auseinander |
| Hintergrund | Hell, kein Boden |

---|---|
| Dauer | 6 s (144 Bilder) |
| Seitenverhältnis | 16:9, Handy: mittiger Zuschnitt |
| Kamera | Dreiviertelansicht 35°, fest. Nur 0–6 s eine ganz langsame Drehung um 10° |
| Produkt 0–3,5 s | Sechs Schichten gleiten gestaffelt auseinander (je 0,2 s versetzt) |
| Produkt 3,5–4,5 s | Stillstand, Schichten schweben minimal |
| Produkt 4,5–6 s | Schichten fahren in umgekehrter Reihenfolge zusammen |
| Hintergrund | Hell, kein Boden, weiche Schatten zwischen den Schichten |

---

## 6. Specs – Bento-Grid

**Ziel:** Die Kerndaten auf einen Blick, ehrlich als Konzept gekennzeichnet.

**Text (EN)**

- Eyebrow: `Specs`
- Headline: `The numbers, imagined.`
- Hinweis direkt unter der Headline: `Concept values. Nothing here has been built or measured.`

| Kachel | Größe | Inhalt |
|---|---|---|
| Battery | groß (2×2) | `38 h` Solo · `14 h` Room – zwei Balken füllen sich |
| Weight | klein | `286 g` |
| Drivers | mittel (2×1) | `4 drivers` – `2 × 40 mm in, 2 × 45 mm out` |
| Switch | mittel (2×1) | `Under 2 seconds` from Solo to Room – Mini-Schleife der Drehung |
| Noise | klein | `Adaptive ANC` – drei Stufen als Punkte |
| Charge | klein | `USB-C` · `10 min → 4 h` |
| Wireless | klein | `Bluetooth 6.0` · `Multipoint` |
| Colours | mittel (2×1) | `Chalk` · `Graphite` – zwei Farbpunkte, beide mit Marigold-Ring |
| Materials | klein | `Recycled aluminium band` · `Replaceable cushions` |

**Beim Scrollen:** Kein Pin. Die Kacheln steigen gestaffelt auf (16 px, 60 ms Versatz), Zahlen zählen
einmal hoch, die Akku-Balken füllen sich. Am Zeiger kippt die Kachel leicht (nur mit Maus).

**Effekte:** Bento Rise, Zähler, Zeiger-Kippung (nur `hover: hover` und `pointer: fine`).

**Handy:** Zwei Spalten, Battery und Switch über die volle Breite, Rest als kleine Kacheln. Kein Kippen.

Keine Video-Szene. Die Mini-Schleife in „Switch“ nutzt 24 Bilder aus S3.

---

## 7. Footer

**Ziel:** Sauber schließen und unmissverständlich sagen, was das hier ist.

**Text (EN)**

- Groß, erste Zeile im Footer: **`Design concept. Not a real product.`**
- Darunter: `Solune One is a portfolio study. It is not for sale, has no price and is not affiliated with any audio manufacturer. All specifications are invented.`
- Letzte Zeile: `Back to top ↑` · `Concept and design: Compass Digital Solutions · compass-ai.at` · `2026`

**Beim Scrollen:** Ruhig. Der Hinweis deckt sich einmal per Line Wipe auf, danach bewegt sich nichts.
Das Wort `SOLUNE` aus dem Hero steht noch einmal sehr blass hinter dem Hinweis.

**Effekte:** Line Wipe, Backdrop Type (statisch).

**Handy:** Gleicher Aufbau, Hinweis in 28 px, einspaltig.

---

## Übersicht der Video-Szenen

| Szene | Abschnitt | Dauer | Bilder (24 fps) | Formate |
|---|---|---|---|---|
| S1 Still | Hero | 5 s | 120 | 16:9 |
| S2 Quarter Orbit | Solo | 4 s | 96 | 16:9 |
| S3 The Turn | Verwandlung | 8 s | 192 | 16:9 |
| S4 Table | Room | 5 s | 120 | 16:9 |
| S5 Drift Apart | Inside | 6 s | 144 | 16:9 |

Gesamt 28 s, 672 Bilder für die MP4-Vorlagen (24 fps), 336 Bilder für die Website (12 fps, WebP).

## Stand der Umsetzung (Schritt 2)

Gebaut wie oben beschrieben, mit diesen Abweichungen:

- **Hero:** Das Produkt verdeckt Teile von `O` und `N` (nicht `O` und `U`).
- **Solo:** Kein Zeiger zwischen Karte und Produkt. Die Stellen am Blocking-Modell sind noch nicht endgültig.
- **The Turn, Handy:** Die Fortschrittslinie liegt waagerecht unter dem Text, nicht senkrecht am Rand.
- **The Turn:** Der Text wechselt die Farbe an einem Punkt (bei 80 % des Hintergrundwechsels) statt
  fließend, damit er durchgehend mindestens 4,5:1 Kontrast hat.
- **Room:** Keine zusätzlichen Ringe über dem Bild; der Puls der Gitter ist in der Bildfolge. Hände am
  Tisch fehlen im Blocking und stehen nur im Prompt-Entwurf.
- **Inside:** Die Teile bleiben am Ende auseinander (kein Zusammenfahren), damit die Karten an ihren Teilen
  stehen bleiben. Die Überschrift macht den Karten Platz, sobald das erste Teil sich löst.
- **Inside, Konzeptbild:** `04_exploded_cup` zeigt fünf Teile mit einem Treiber; Seite und Blocking zeigen
  sechs Teile mit zwei Treibern. Das Bild steht nur in der ruhigen Fassung.
- **Gitter:** Die feine Lochung ist im Blocking nicht modelliert (glatte Aluminium-Scheibe).

## Drehung und Gelenk (festgelegt)

- **Drehung:** 90° je Muschel, gegenläufig. Die Gitter zeigen in Solo seitlich nach außen und nach der
  Drehung nach vorne.
- **Gelenkgabel:** Eine schlanke Gabel hält jede Muschel an ihren beiden Seiten und dreht mit ihr.
  Nach der Drehung liegen die Gabelzapfen auf der Linie durch beide Muscheln; um diese Linie klappen
  Bügel und Gabeln.
- **Ausziehbarer Bügel:** Slider an beiden Seiten. Solo = ausgezogen, hoher Bogen. Vor dem Klappen
  fährt er in 0,5 s ein. Room = flacher Bogen als Basis, die Muscheln sitzen mittig darauf.
- **Pads:** Drei flache Gummipads an der Bügelkante, die im Room-Modus unten liegt. In Solo ist das
  die hintere Kante; die Pads sind bündig und von vorn nicht zu sehen.
- **Prüfung:** `blender -b --factory-startup -P blender/build_scenes.py -- --check` prüft Bild für Bild
  auf Durchdringungen und darauf, dass das Produkt im handy-sicheren Bereich bleibt.

- **Specs:** Keine Kipp-Bewegung am Zeiger.
