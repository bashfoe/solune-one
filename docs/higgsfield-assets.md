# Solune One – Assets für die spätere Generierung

Stand: Planung. **Es wurde nichts generiert, kein Higgsfield-Aufruf, keine Credits.**
Alles, was die Seite heute zeigt, ist Blocking aus Blender (`blender/build_scenes.py`).

Design concept. Not a real product. Für alle Prompts gilt: frei erfundenes Aussehen, keine
Markennamen, keine Logos, kein Text im Bild, keine Fotos oder Zeichnungen realer Produkte als Vorlage.

## Aufbau

- **S1–S4 sind eine durchgehende Kamerafahrt** (22 s, eine Kamera, kein Schnitt). Sie wird in vier
  Teilstücken erzeugt und danach aneinandergehängt. Das letzte Bild eines Teils ist das erste Bild
  des nächsten; diese Übergangsbilder liegen als PNG vor und dienen als Start- und Endbild.
- **S5 „Inside“ ist ein eigener Clip** nach einem bewussten Schnitt.

| Teil | Abschnitt | Sekunden der Fahrt | Dauer | Startbild | Endbild |
|---|---|---|---|---|---|
| S1 Still | Hero | 0–5 | 5 s | `k0-start.png` | `k1-hero-to-solo.png` |
| S2 Quarter Orbit | Solo | 5–9 | 4 s | `k1-hero-to-solo.png` | `k2-solo-to-turn.png` |
| S3 The Turn | Verwandlung | 9–17 | 8 s | `k2-solo-to-turn.png` | `k3-turn-to-room.png` |
| S4 Table | Room | 17–22 | 5 s | `k3-turn-to-room.png` | `k4-end.png` |
| S5 Drift Apart | Inside | eigener Clip | 6 s | – | – |

## Vor dem Generieren zu prüfen (ich habe das nicht nachgeschlagen)

- Welche Clip-Längen Seedance 2.5 zulässt. S3 ist mit 8 s der längste Clip.
- Ob Start- **und** Endbild je Clip angenommen werden. Darauf beruht die nahtlose Verkettung.
- Ob 720p und 1080p als Ausgabe wählbar sind und was sie kosten.
- Ob ein Referenzvideo für die Kamerafahrt angenommen wird. Die Prompts funktionieren auch ohne.

## Gemeinsame Vorgaben

| | |
|---|---|
| Seitenverhältnis | 16:9, Querformat, für alle Clips. Es gibt keine Hochformat-Fassung |
| Auflösung | **720p (1280×720)** für S1, S2, S4, S5 · **1080p (1920×1080)** nur für S3 „The Turn“ |
| Bildrate | 24 fps als Vorlage; für die Website wird auf 12 fps ausgedünnt |
| Handy-sicherer Bereich | Die mittleren **45 % der Bildbreite**, volle Höhe. Das Produkt muss in jedem Bild vollständig darin liegen |
| Zuschnitt Handy bei 720p | x 352–928, y 0–720 (576×720, entspricht 4:5) |
| Zuschnitt Handy bei 1080p | x 528–1392, y 0–1080 (864×1080, entspricht 4:5) |
| Hintergrund hell | exakt `#F5F5F7`, nahtlos, ohne Horizont |
| Hintergrund dunkel | exakt `#101012` |

Die Seite schneidet selbst zu (der Player zeichnet „cover“ um die Bildmitte). Es muss kein zweites
Video erzeugt werden; wichtig ist nur, dass das Produkt mittig bleibt.

**Hintergrund und Transparenz.** Die Blocking-Bildfolge von S1–S4 hat einen transparenten
Hintergrund. Die Seite färbt die Bühne selbst (hell, dann dunkel) und legt das Wort „SOLUNE“ hinter
das Produkt. Für das fertige Material heißt das:

- **S1 muss freigestellt werden**, sonst kann das Wort nicht hinter dem Produkt stehen.
- S2–S4 dürfen einen eingebackenen Hintergrund haben, wenn er exakt die Farben oben trifft. Weicht
  er ab, sieht man am Handy eine Kante zwischen Bild und Textfläche.

### Produktbeschreibung für alle Prompts

> A pair of over-ear headphones of an original, invented design. Two round, softly bulging ear cups
> with matte cream-white shells, no logo, no buttons, no text. The outer side of each cup is a
> speaker grille: a slightly domed disc of finely perforated brushed aluminium with a thin warm
> marigold ring around its rim. The inner side has a thick knitted cushion in marigold orange.
> One wide band of brushed aluminium with a grey fabric lining joins the cups; it extends on a
> slider at each side. At each end a round aluminium joint knob and a slim aluminium fork that
> holds the cup at its two sides, as on real headphones. Minimal, calm, product-photography look, soft studio light, no brand marks.

### Referenzbilder (liegen vor)

`assets/reference/` enthält zehn Konzeptbilder des Designs (siehe dortige `README.md`, mit Job-IDs).
Sie dienen als `image_references` für alle Standbilder und Clips, damit das Videomodell Form, Farbe
und Details nicht neu erfindet. Zuordnung: K0/K1 → `01_hero_front`, K2 → `00_master_3-4_grille`,
K3/K4 → `14_room_mode_studio` und `03_room_mode_table`, K5 → `04_exploded_cup`, für Drehungen
zusätzlich `10_turnaround_sheet_8views`. Auf der Seite stehen fünf davon als Platzhalter
(`public/reference/`): Bento-Kacheln Drivers, Colours, Materials und Inside in der ruhigen Fassung.

**Abweichung:** `04_exploded_cup` zeigt fünf Teile mit einem Treiber. Seite und Blocking zeigen sechs
Teile mit zwei Treibern (Room und Solo). Für K5 braucht es ein neues Bild mit sechs Teilen.

## Bilder: Übergangsbilder der Kamerafahrt

Aus der Blocking-Fahrt exportiert, 1920×1080, mit Hintergrundfarbe. Sie zeigen Kameraposition,
Größe und Haltung an jeder Grenze. Für die Generierung wird jedes zuerst als fertiges Standbild
erzeugt (Blocking-PNG als Kompositionsvorlage) und dann als Start- bzw. Endbild der Clips verwendet.

| ID | Zeitpunkt | Blocking-PNG | Zeigt | Zuschnitt Handy (1080p) |
|---|---|---|---|---|
| K0 | 0 s | `blender/keyframes/k0-start.png` | Solo-Haltung frontal, heller Hintergrund | x 528–1392 |
| K1 | 5 s | `blender/keyframes/k1-hero-to-solo.png` | wie K0, 12 % näher | x 528–1392 |
| K2 | 9 s | `blender/keyframes/k2-solo-to-turn.png` | Dreiviertelansicht, 55° rechts, 8° hoch, heller Hintergrund | x 528–1392 |
| K3 | 17 s | `blender/keyframes/k3-turn-to-room.png` | Room-Haltung auf dem Tisch, 25° rechts, 15° hoch, dunkel | x 528–1392 |
| K4 | 22 s | `blender/keyframes/k4-end.png` | Tisch aus der Distanz, 30° hoch, dunkel | x 528–1392 |
| K5 | S5, Ende | `public/sequences/s5/0072.webp` | Ohrmuschel waagrecht in sechs Teilen | kein Zuschnitt: Handy nutzt `s5m` |
| K5m | S5 Handy, Ende | `public/sequences/s5m/0072.webp` | dieselben Teile senkrecht, Polster oben | x 352–928 (720p) |

**Prompt-Entwurf K0 / K1:** Produktbeschreibung + „Seen straight from the front at eye level,
floating, centred, occupying the middle 36 percent of the frame width (K1: 40 percent). The outer
grilles face left and right, so only their thin marigold rims are visible. Seamless light grey
background #F5F5F7.“

**Prompt-Entwurf K2:** Produktbeschreibung + „Three-quarter view from 55 degrees to the right and
8 degrees above, floating, centred. The near cup shows its aluminium grille with the marigold rim,
the far cup shows its marigold knit cushion. Seamless light grey background #F5F5F7.“

**Prompt-Entwurf K3:** Produktbeschreibung + „Transformed into a small stereo table speaker: both
ear cups standing side by side, close together, their aluminium grilles with marigold rims facing the
viewer and completely unobstructed; the band lies flat underneath both cups as the base, its
sliders pushed in so the bow is shallow, the cups sitting centred on it, each held from below by
its slim fork; a joint knob at each front corner, three flat rubber pads on the table, soft
contact shadows. Nothing floats. On a dark matte table, one warm pool of light,
near-black background #101012. Seen from 25 degrees to the right and 15 degrees above, centred.“

**Prompt-Entwurf K4:** wie K3 + „Seen from further away, 30 degrees above the table, the speaker
small in the centre. Around it three or four simple glasses, a bowl and a plate in muted dark tones.“

**Prompt-Entwurf K5:** Produktbeschreibung + „One single ear cup taken apart along its own
horizontal axis into six parts floating in a row with even gaps, from left to right: marigold knit
cushion, dark inner driver, cream-white shell with the joint knob and a short piece of the aluminium
band rising from it, a slim battery cell, dark outer driver, and on the right the domed perforated
aluminium grille with its marigold rim. Camera 40 degrees off the axis, slightly above, long lens,
so the faces of the parts and the grille are visible. Seamless light grey background #F5F5F7.
Illustrative, not a technical drawing, no labels.“ K5m: dieselben Teile senkrecht gestapelt,
Polster oben, Gitter unten, Dreiviertelansicht 20° von oben.

## Videos

Die Blocking-MP4 zeigen Kamerafahrt und Timing in 1920×1080 bei 24 fps. Sekundenangaben in den
Prompts zählen jeweils ab Beginn des Teilstücks.

### S1 „Still“ – Hero

| | |
|---|---|
| Seitenverhältnis · Dauer | 16:9 · 5 s |
| Auflösung geplant | 720p |
| Kamerafahrt-Vorlage | `blender/mp4/s1-still.mp4` |
| Start- / Endbild | K0 / K1 |
| Ersetzt | Bilder 1–61 von `public/sequences/main/` |
| Zuschnitt Handy | x 352–928, y 0–720. Am Ende der Zufahrt ist das Produkt am breitesten |
| Besonderheit | Freistellen (transparenter Hintergrund), siehe oben |

**Prompt-Entwurf (Seedance 2.5):** Produktbeschreibung, Startbild K0, Endbild K1.
- 0–5 s: The headphones float perfectly still, front view at eye level. The camera pushes in very
  slowly, about 12 percent closer by the end, easing to a stop. No pan, no tilt, no rotation.
- 0–5 s: A soft key light travels once from the left side to the right side across the shells and
  the marigold rims.
- Background stays seamless light grey #F5F5F7. Nothing else moves. No text, no logo.

### S2 „Quarter Orbit“ – Solo

| | |
|---|---|
| Seitenverhältnis · Dauer | 16:9 · 4 s |
| Auflösung geplant | 720p |
| Kamerafahrt-Vorlage | `blender/mp4/s2-quarter-orbit.mp4` |
| Start- / Endbild | K1 / K2 |
| Ersetzt | Bilder 61–109 von `public/sequences/main/` |
| Zuschnitt Handy | x 352–928, y 0–720. Drehpunkt der Kamera ist die Produktmitte |

**Prompt-Entwurf:** Produktbeschreibung, Startbild K1, Endbild K2.
- 0–4 s: Starting from rest, the camera orbits smoothly around the floating headphones, from the
  front to 55 degrees to the right, rising gently to 8 degrees above eye level and moving slightly
  further away. Ease in, ease out.
- 2.0 s: Both cushions give way very slightly and settle again, as if pressed by a soft touch.
- 4 s: End on the three-quarter view; the near cup shows its aluminium grille and marigold rim.
- Seamless light grey background #F5F5F7.

### S3 „The Turn“ – Verwandlung (Höhepunkt)

| | |
|---|---|
| Seitenverhältnis · Dauer | 16:9 · 8 s |
| Auflösung geplant | **1080p** |
| Kamerafahrt-Vorlage | `blender/mp4/s3-the-turn.mp4` |
| Start- / Endbild | K2 / K3 |
| Ersetzt | Bilder 109–205 von `public/sequences/main/`, Mini-Schleife in der Kachel „Switch“ |
| Zuschnitt Handy | x 528–1392, y 0–1080 |
| Besonderheit | Der Wechsel hell → dunkel liegt zwischen Sekunde 1 und 3. Die Seite färbt Bühne, Text und Navigation genau in diesem Fenster um (`src/main.ts`, Kapitel „turn“) |

**Prompt-Entwurf:** Produktbeschreibung, Startbild K2, Endbild K3.
- 0–2.5 s: Each ear cup turns 90 degrees in the swivel of its fork, in opposite directions: the
  aluminium grilles with their marigold rims go from facing sideways to facing forward. Smooth
  ease in and out. Meanwhile the camera drifts slowly back from 55 toward 40 degrees to the right.
- 1–3 s: The seamless light grey background #F5F5F7 fades to near-black #101012; the light becomes
  one warm pool from above.
- 2.5–3 s: The band retracts on its two sliders; the tall bow becomes a shallow one.
- 3–4.9 s: Band and forks fold slowly backward and down, passing behind the cups without touching
  them, until the band is underneath them. The cups do not move.
- 4.9–5.5 s: The band turns flat under both cups, bow to the back, and becomes the base: the cups
  sit centred on it, a joint knob at each front corner, flat rubber pads underneath. The grilles
  stay completely unobstructed. The camera continues to 25 degrees to the right, 10 degrees above.
- 5.5–7.2 s: The whole object lowers and settles softly onto a dark matte table: the rubber pads touch,
  the cups rest on the base, a soft contact shadow appears. Nothing floats. The camera
  descends with it.
- 7.2–8 s: Stillness. The marigold rims glow once, softly, and fade. Camera ends 15 degrees above
  the table. Both grilles face forward: a small stereo speaker.
- The motion is simple and elegant: turn, fold, set down. No visible screws, hinges or mechanical
  detail. No text, no logo.

### S4 „Table“ – Room

| | |
|---|---|
| Seitenverhältnis · Dauer | 16:9 · 5 s |
| Auflösung geplant | 720p |
| Kamerafahrt-Vorlage | `blender/mp4/s4-table.mp4` |
| Start- / Endbild | K3 / K4 |
| Ersetzt | Bilder 205–265 von `public/sequences/main/` |
| Zuschnitt Handy | x 352–928, y 0–720. Nur der Lautsprecher muss im Bereich bleiben; Gläser, Schale und Teller dürfen am Handy abgeschnitten sein |
| Besonderheit | Die Seite legt Text über die linke obere Ecke und drei Notizen an den linken und rechten Rand. Dort ruhig und eher dunkel bleiben |

**Prompt-Entwurf:** Produktbeschreibung, Startbild K3, Endbild K4.
- 0–5 s: The speaker stands still on the dark matte table, both grilles facing forward. Starting
  from rest, the camera pulls back steadily to almost twice the distance while rising from 15 to 30
  degrees above the table and drifting from 25 to 10 degrees to the right.
- 0–5 s: On the table: three or four simple glasses, a bowl, a plate, in muted dark tones. Warm
  evening light from one side. Hands may rest at the edge of the frame; no faces.
- 1.5 s and 3.5 s: The marigold rims glow softly for a moment, like a beat.
- 2.4–3.0 s: A hand sets one glass down at the right edge of the table.
- Near-black background #101012. No text, no logo, no brand marks.

### S5 „Drift Apart“ – Inside (eigener Clip nach dem Schnitt)

| | |
|---|---|
| Seitenverhältnis · Dauer | 16:9 · 6 s |
| Auflösung geplant | 720p |
| Kamerafahrt-Vorlage | `blender/mp4/s5-drift-apart.mp4` (waagrecht, Desktop) · `blender/mp4/s5m-drift-apart.mp4` (senkrecht, Handy) |
| Ersetzt | `public/sequences/s5/` und `public/sequences/s5m/` (je 72 Bilder) |
| Zuschnitt Handy | `s5`: keiner, am Handy läuft `s5m`. `s5m`: x 352–928, y 0–720 |
| Besonderheit | Die Seite setzt am Desktop sechs Textkarten mit Linie an die Endlage der Teile (`src/s5-anchors.json`, aus Blender). Kamera fest, Endlage der Teile wie im Blocking, sonst zeigen die Linien daneben |
| Kosten | Zwei Clips statt einem. Sparvariante: nur `s5` erzeugen und am Handy ebenfalls zeigen (dann Handy-Layout anpassen) |

**Prompt-Entwurf `s5`:** Produktbeschreibung (eine Ohrmuschel), Endbild K5, Referenz `04_exploded_cup`.
- 0 s: One single ear cup, upright as when worn, its axis horizontal, fully assembled; a short piece
  of the aluminium band with the joint knob rises from it. Camera fixed, 40 degrees off the axis.
- 0.3–4.3 s: Six parts leave one after another along the axis, the outermost first, each taking
  1.5 seconds, starting half a second apart: the aluminium grille with the marigold rim, the outer
  driver, the battery, the shell (it barely moves and keeps the band), the inner driver, the
  marigold knit cushion.
- 4.3–6 s: All parts hover in a row with even gaps, almost still. The camera does not move.
- Seamless light grey background #F5F5F7. Illustrative, not a technical drawing. No labels, no text.

**Prompt-Entwurf `s5m`:** wie `s5`, aber die Ohrmuschel liegt, Polster oben; die Teile lösen sich
entlang der senkrechten Achse. Dreiviertelansicht 20° von oben, die Kamera dreht 0–6 s langsam um 10°.

## Fertiges Material einsetzen

Der Player lädt, was im Ordner liegt und was `public/sequences/manifest.json` an Bildanzahl nennt.
Die vier Teilstücke werden zu einer Bildfolge verkettet; das doppelte Bild an jeder Grenze entfällt
(`trim=start_frame=1` bei S2–S4).

```bash
ffmpeg -i s1.mp4 -i s2.mp4 -i s3.mp4 -i s4.mp4 -filter_complex "[0:v]scale=1280:720[a];[1:v]trim=start_frame=1,setpts=PTS-STARTPTS,scale=1280:720[b];[2:v]trim=start_frame=1,setpts=PTS-STARTPTS,scale=1280:720[c];[3:v]trim=start_frame=1,setpts=PTS-STARTPTS,scale=1280:720[d];[a][b][c][d]concat=n=4,fps=12" -c:v libwebp -quality 80 public/sequences/main/%04d.webp
```

Danach in `manifest.json` bei `main` den Wert `count` auf die neue Bildanzahl setzen. Die Standbilder
in `index.html` (`main/0001`, `0085`, `0109`, `0205`, `0253`, `0115`) sind einzelne Bilder derselben
Folge; ändert sich die Bildanzahl, die Nummern dort anpassen. Die Zeitanteile der Abschnitte stehen
als `data-seconds` an den Kapiteln in `index.html`.
