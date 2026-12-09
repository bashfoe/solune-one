# Nachtprotokoll Solune One (08.–09.12.2026)

Auftrag: finales Blender-Modell, Film rendern, in die Website einbauen. Vollständiger Auftrag: siehe
Chat; Kurzfassung der Phasen steht unten. Eine neue Sitzung kann allein mit dieser Datei weitermachen.

**Ordner:** Der Auftrag nennt `~/Code/portfolio-headphone-concept`; den gibt es auf diesem Mac nicht.
Gearbeitet wird in `/Users/bashfoe/Code/solune-handover` (gleicher Inhalt, Übergabe-Kopie).

**Werkzeuge:** Blender 5.2.5 LTS unter `/Applications/Blender 5.2.app/Contents/MacOS/Blender`
(daneben liegt 5.3.0 als `Blender.app`; nicht benutzt). ffmpeg, cwebp, img2webp vorhanden.
Cycles: METAL, „Apple M5 Max (GPU - 40 cores)“.

## Verlauf

- 20:52 Start. Dokumente, Referenzen und build_scenes.py gelesen. `npm install` ok.
- 20:55 HDRI `blender/hdri/studio_small_09_4k.exr` (Poly Haven, CC0) geladen, Quelle in `blender/hdri/SOURCE.md`.
- 21:00 Zwei kleine Eingriffe in `blender/build_scenes.py`, Mechanik unverändert:
  `main()` läuft nur noch beim direkten Aufruf (damit build_final.py die Datei importieren kann);
  in `check()` fehlte die Schleifenzeile vor der Kollisionsausgabe (Einrückungsfehler), ergänzt.
- 21:02 `blender/build_final.py` steht: Klasse `Final` überschreibt nur die Teile-Bauer von `Build`
  (cup, strap, knob, fork, box) sowie Welt, Licht, Render-Einstellungen. `journey()` und `s5()` aus
  build_scenes.py laufen unverändert, also gleiche Rigs, Keyframes, Kamera, Szenen MAIN, S5, S5M.
  Gitter: 963 echte Löcher (Boolean), 1 mm, Ringe im 2-mm-Raster, glatter Rand, Vlies dahinter.
  `-- --check`: 529 Bilder, kein Treffer; kleinster Handy-Rand 4,8 %.

## Phase 2 – Qualitätsrunden (Bilder: `docs/screenshots/final_test_N.png`, `…_compare.png`)

Testbilder: 1 = MAIN Bild 217 (k2), 2 = MAIN Bild 409 (k3), 3 = MAIN Bild 1 (Hero),
4 = S5 Bild 120 (alle Teile auseinander; statt der wörtlichen „Mitte“, weil die Referenz
`23_exploded_6parts_v2` den auseinandergezogenen Zustand zeigt).

- Runde 1 (21:02): Alu spiegelte stellenweise schwarz, Produkt insgesamt zu dunkel. → grauer Sockel
  unter der HDRI, hellere Alu-Grundfarbe.
- Runde 2: Alu hell, aber flach; Strick wirkte wie Schwamm. → feinere Zellen, weniger Bump.
- Runde 3: Gitter brannte je nach Pose weiß aus. Ursache gesucht und gefunden: Durch einen Fehler von
  mir hingen die Studiolampen gar nicht in der Szene (alles Licht kam aus der HDRI). Behoben.
- Runde 4 (21:13): Lampen neu eingestellt (Key 1,6 m weich und warm oben links, hartes Kantenlicht
  hinten, Füll rechts, Top, kleines Streiflicht), HDRI nur noch für Spiegelungen (Stärke 0,35,
  Spitzen gekappt). Ergebnis: Form-Schatten, cremige Schale, Alu mit Verlauf, Löcher klar sichtbar,
  Kante auf Dunkel abgesetzt. Das ist der Stand für den Film.
- Ehrliche Einschätzung: sauberes Produktrendering, nah an den Referenzen in Form, Farbe und Material.
  Schwächer als die Referenzfotos: kein „Bow-Tie“-Glanz auf Gitter und Knöpfen, Innenteile (Treiber,
  Akku, Schale innen) schlicht, Strick weniger plastisch.

## Phase 3 – Film

Messung bei 512 Samples, Noise 0,005, 1920×1080, OIDN: 4,5–6,0 s je Bild.
Rechnung: 816 Bilder × 6 s ≈ 82 min, Schatten-Pass (181 Bilder, 128 Samples) ≈ 5 min, mit 20 % Puffer
≈ 1 h 45 min. Frist 06:30 ist weit entfernt, deshalb keine Abstriche bei den Samples.
Start: `caffeinate -dims blender/render_final.sh` (fortsetzbar, Log `.render/final/render.log`).
Reihenfolge: erst die ungeraden Bilder (die die Website bei 12 fps nutzt), dann die geraden.
Table und Requisiten des Blockings werden nicht gerendert (Low-Poly passt nicht zum Produkt);
der Tisch ist nur Schattenfänger im Schatten-Pass `.render/final/main_shadow/` (ab Bild 337).
- 21:15 Film gestartet (Hintergrund, `caffeinate`). Tempo 4,4–4,8 s je Bild.
- 21:16 `src/ring-anchors.json` (Lage der zwei Marigold-Ringe bei Sekunde 7,55 von The Turn) wird von
  build_final.py geschrieben. Drei Nahaufnahmen für die Bento-Kacheln: `-- --bento` →
  `.render/final/bento/{grille,front,cushion}.png`.
- 21:18 Website vorbereitet: Ring-Puls per CSS (`.rings`, Variable `--pulse` aus main.ts), Alt-Texte
  ohne „Low-poly placeholder“, Inside-Standbild und Bento-Bilder zeigen auf die neuen Renderings,
  `scripts/screenshots.mjs` löscht nur noch seine eigenen Dateien (vorher den ganzen Ordner
  `docs/screenshots/`, also auch die Testbilder). `npm test` und `npm run build` grün.
  `blender/publish_final.sh` angelegt (PNG → WebP 1280×720 mit Alpha, Manifest, Bento-Bilder).

- 21:55 Alle Website-Bilder fertig (ungerade Bilder: main 265, s5 72, s5m 72; Schatten 97 Bilder ab 337).
  Der Job läuft weiter mit den geraden Bildern (nur für einen 24-fps-Master, die Website braucht sie nicht).

## Phase 4 – Einbau

- 21:57 `blender/publish_final.sh`: `public/sequences/{main,s5,s5m}/NNNN.webp` (1280×720, Alpha, Q 82),
  `manifest.json`, Bento-Bilder `public/reference/final_{grille,front,cushion}.webp`. Sequenzen 14 MB.
  Schatten ist mit 0,55 Deckkraft in die Room-Bilder eingerechnet (keine eigene Ebene: ein Bild weniger
  je Frame zu laden, kein zweiter Canvas).
- Ring-Puls am Ende von The Turn per CSS; Screenshot `docs/screenshots/desktop-10-turn-ring-pulse.png`.

## Phase 5 – Prüfung

- 22:00 `npm test` (6 bestanden), `npm run build`, `npm run screenshots -- --video` → keine Konsolenfehler,
  `docs/screenshots/desktop-*`, `phone-*`, `docs/preview-scroll.mp4`.
- 22:03 awwwards:jury gegen den Production-Build (Port 4400, Werkzeuge in `.render/jury-tools/`, Belege
  in `.jury/127.0.0.1-4400/`). Unabhängiger Kritiker: 6,9. Scorecard: `.jury/127.0.0.1-4400/scorecard.md`.
- 22:06 Behoben: Kontrast (`--ink-2` #636368), Überlauf (`overflow-x: clip` an `.scene`), Hover für
  „See it turn“/„Back to top“, Fokusring der Navigation, og-/twitter-Angaben, `public/404.html`.
  Danach erneut Tests, Build, Screenshots: grün, keine Konsolenfehler. Server auf 4400 beendet.
- 22:08 Offen: gerade Bilder (Stand main 426/529, danach s5, s5m, Schatten); `docs/morning-report.md`.

- 22:35 Renderjob fertig (`@@ done`): main 529, s5 144, s5m 144, Schatten 193 Bilder.
- 22:40 Scrollen ruckelte (ein Bildwechsel nur alle 20–55 px). Behoben: `publish_final.sh` nimmt jetzt alle
  Bilder (24 fps, `EVERY=2` für 12 fps), veröffentlicht mit `Q=72` → 26 MB gesamt (Desktop lädt 24,4 MB,
  Handy 23 MB); `src/sequence.ts` blendet zwischen zwei Bildern über. Standbild-Nummern in `index.html`
  angepasst (n → 2n−1).
- 22:40 Handy: Wortmarke einzeilig auf Bügelhöhe, Solo-Text direkt unter dem Produkt, Room-Text 15 svh
  höher; ruhige Version: Room-Text rückt an das Standbild. Tests, Build, Screenshots, Video neu: grün.

- 23:00 Schärfe: Website-Bilder jetzt 1920×1080, Q 78, 24 fps (45 MB; Handy lädt jedes zweite Bild).
  Player zeigt im Stand ein ganzes Einzelbild. 4K-Pass gestartet: `caffeinate -dims blender/render_4k.sh`
  → `.render/final4k/` (jedes zweite Bild, 17 s je Bild, Log `.render/final4k/render.log`, fortsetzbar).
- 23:20 Redesign „Sol → Lune“: Journey beginnt auf Marigold mit Sonnenscheibe (`.orb`), die Nacht wächst als
  Graphit-Scheibe (`.night`, `--t`) über das Bild; Wortmarke wird beim Scrollen breiter; Akku-Kachel
  Marigold, Switch-Kachel Graphit, Footer Graphit mit Marigold-Wortmarke; Papierton statt Grau.
- 23:35 Zweiter Jury-Check (neuer Kritiker): 7,05 (vorher 6,9). Behoben: Nav-Hover, Nav in der ruhigen
  Version, 404 im Markenlook, „Concept“ als Link zum Hinweis. Offen: Handy-Leerraum, Kartenrest am
  Übergang Room → Inside, Gitter am rechten Rand von Inside, 4K-Bilder einbauen
  (`W=3840 H=2160`-Variante von `publish_final.sh` aus `.render/final4k`, noch nicht geschrieben).

- 23:50 Auftrag erweitert (Nutzer): drei offene Punkte beheben, Design aufwendiger, Zeit bis morgen.
  Erledigt: Inside wird am Desktop ganz gezeigt (`min(94vw, 167vh)`), Room-Text blendet vor dem Abschnittsende
  aus (`--exit`), Handy: Zahlen und Metazeile füllen den Leerraum. Neu: Hero-Auftakt (Sonne, Buchstaben,
  Produkt), Körnung, aktive Navigation, große Zahlen in Solo (`.fig`), Klangringe in Room (`.waves`,
  `--room`), Laufband (`.band`), nummerierte Teile und Raster in Inside, Farb-Diptychon (`.colours`,
  Bilder aus `build_final.py -- --colours` → `public/reference/colour_*.webp`), Datenblatt (`.sheet`),
  Nav mit eigenem Grund außerhalb der Reise (`.solid`). Handy lädt `sequences/main-m` (1280, 12 fps).
- 00:05 Dritter Jury-Check läuft (Belege in `.jury/127.0.0.1-4400/`, alte Karten `scorecard-1.md`, `-2.md`).
- 00:05 4K: erster Durchgang (ungerade Bilder) fast fertig; ein zweiter Job wartet auf `@@ done` und rendert
  dann die geraden Bilder (`@@ done24` im Log `.render/final4k/render.log`). Falls er nicht läuft:
  `blender ... build_final.py -- --render main s5 s5m --every 1 --scale 200 --samples 512 --noise 0.005 --out $PWD/.render/final4k`.
  Danach einbauen: `F=.render/final4k SCENES="main s5" W=2560 H=1440 Q=76 blender/publish_final.sh`,
  Größe und Scroll-Ruckeln prüfen; Handy-Sätze `main-m`, `s5m` bleiben.

- 00:25 Dritter Jury-Check: 7,2 (6,9 → 7,05 → 7,2). Behoben: Handy-Farbfelder, einheitliche Headline-Schrift,
  404 als Vite-Seite (`404.html`, `src/404.ts`, `vite.config.ts`) mit Hausschrift, Auftakt kürzer und Produkt
  im ersten Bild, CTA als Pille, Fokusringe, ruhige Version (Bühne 58svh). Tests, Build, Screenshots grün.

- 00:40 Probe mit den 4K-Bildern: 2560×1440 ist im Retina-Ausschnitt deutlich schärfer als 1920×1080.
  Größe: 28 MB bei 12 fps, also rund 56 MB bei 24 fps (Desktop). Entscheidung: 2560×1440, 24 fps, Q 76 für
  `main` und `s5`, sobald `@@ done24` im 4K-Log steht. Probe-Satz wieder entfernt, Seite läuft bis dahin
  mit 1920×1080.

- 02:21 4K fertig (`@@ done24`): main 529, s5 144, s5m 144 Bilder in `.render/final4k` (2,3 GB), keine Fehler im Log.
- 02:25 Eingebaut mit `F=.render/final4k SCENES="main s5" W=2560 H=1440 Q=76 blender/publish_final.sh`:
  `main` 57 MB, `s5` 8,5 MB, `main-m` 11 MB, `s5m` 2,6 MB (zusammen 79 MB, `dist` 101 MB). Tests 6/6, Build grün,
  Screenshots und Video neu, keine Konsolenfehler. Scroll-Messung am Desktop (Retina 2000×1150): im Mittel
  16,5 ms je Bild, schlechtestes Bild 17 ms. Handy lädt weiter `main-m`.
- 02:30 Vierter Jury-Durchgang mit neuem Kritiker gestartet (alte Karte → `scorecard-3.md`). Messwerte:
  0 Fehler, kein Überlauf, 0 schwere axe-Fehler, 60 fps, Handy-LCP 1020 ms, CLS 0,001, Audit 0 FAIL.

- 02:35 Vierter Jury-Durchgang: 7,5 (6,9 → 7,05 → 7,2 → 7,5), Karte `.jury/127.0.0.1-4400/scorecard.md`.
  Danach behoben (nicht neu bewertet): Farbbilder ohne Lazy-Loading, ruhige Version zeigt am Desktop das ganze
  Produkt unter der Nav, Körnungsnaht am Handy weg, h1 bricht zwischen den Sätzen, Fokusring ums Logo, 404-Sonne
  bewegt sich. README (4K, `--colours`, 404), `render_4k.sh` auf alle Bilder, Farbkommentar in style.css korrigiert.
  Tests 6/6, Build grün, Screenshots und Video neu. Offen: siehe `docs/morning-report.md`.

- 9.12. vormittags, Paket 1 nach Jury-Liste: Room-Notizen mit Haarlinie und Punkt statt Kästen, Solo und Turn
  am Desktop unten links (Kennzahl unten rechts), Handy-Turn größer und mittig, Scrollstrecken gekürzt
  (Reise 100/210/300/180 vh, Inside 300 vh; Seite 18.349 → 14.479 px), Farbbilder `fetchpriority="low"`,
  Startbild mit `srcset` (Handy lädt `main-m/0001.webp`). Tests 6/6, Build grün, Screenshots und Video neu.
  Fünfter Jury-Durchgang: wieder 7,5 (alte Karte `scorecard-4.md`). Die behobenen Punkte sind von der Liste
  verschwunden, der neue Kritiker nennt andere: Auftakt, Handy-Leerflächen in Room und Inside, Explosionsansicht
  nach links offen, 404, Inhalt zu dünn.

- 9.12., Paket 2 und Farbe: `--sun` #f55d0a (sattes Orange), `--sun-hi` #ff8433, dunkle Schrift darauf #2e1300,
  theme-color angepasst. Neuer Abschnitt `.joint` nach Room: drei Punkte zum Gelenk und eine Bühne, auf der man
  die Kapseln selbst dreht (Regler, Ziehen, Pfeiltasten; rastet in die nähere Endlage). `Sequence` nimmt als
  fünften Parameter eine Quelle und zeichnet deren Bilder (kein zweiter Download). Nav bleibt über dem Abschnitt
  klar. Screenshot `joint` ergänzt (24 je Ansicht). Tests 6/6, Build grün. Sechster Jury-Durchgang: 7,4
  (alte Karte `scorecard-5.md`); das Ziehen bewertet der Kritiker nicht, weil Standbilder es nicht zeigen.
  Danach: Fokusring und 404-Ziffer auf Orange in Tinte statt Braun.

- 9.12., Explosionsansicht: in `build_final.py` Akku als ummantelte Zelle mit Band, Schutzplatine, zwei Bauteilen
  und Stecker (gleiche Hülle 36 × 7 × 50 mm), Treiber mit hellem Stahlkorb und Marigold-Ring um die Staubkappe.
  `--check`: 529 Bilder, kein Treffer; `.blend` jetzt 150 Objekte, 18 Materialien. Neu gerendert: `s5` in 4K
  (`.render/final4k/s5`), `s5m` in 1080p (`.render/final/s5m`), je 144 Bilder, fertig 10:50, keine Fehler.
  Alte Bilder liegen in `.render/final4k/s5_old` und `.render/final/s5m_old` (können weg). Veröffentlicht mit
  `F=.render/final4k SCENES=s5 W=2560 H=1440 Q=76` und `SCENES=s5m`. `main` nicht neu gerendert (Teile dort verdeckt).
  Inside-Überschrift bleibt am Desktop stehen, unten links. Tests 6/6, Build grün, Screenshots und Video neu.
  Nicht neu bewertet.

- 9.12., siebter Jury-Durchgang nach der neuen Explosionsansicht: 7,5 (alte Karte `scorecard-6.md`). Akku und
  Treiber stehen nicht mehr auf der Liste. Oben jetzt: Handy-Leerflächen (Turn, Room, Inside), Auftakt-Messwert,
  Inside-Bild zur Halbzeit einseitig, Handy-Startbild bei 2x weich.

- 9.12., Nutzerwunsch 360 Grad, Specs, Handy: `build_final.py -- --spin` rendert je Farbe 72 Ansichten
  (1120×1200, Produkt dreht, Licht bleibt) nach `.render/final/spin/<farbe>/`; `publish_final.sh` legt sie nach
  `public/sequences/spin-<farbe>/`. Seite: `.colour__spin` (Ziehen mit Auslauf, Pfeiltasten, `role="slider"`).
  Specs neu als 12-Spalten-Raster `.bento--v2` (Orange, Graphit, Marigold, Papier; Kachel „Colours" entfällt).
  Handy: Room-Notizen einzeln statt angeschnittener Reihe, Turn-Wort wieder direkt unter dem Produkt,
  `main-m` jetzt 1600×900 (15 MB), Startbild am Handy aus der großen Datei.

- 9.12. 11:12 Drehbilder fertig (144, keine Fehler), veröffentlicht mit `SCENES=" " blender/publish_final.sh`
  (ein Leerzeichen: keine Filmfolge neu kodieren, sonst überschreibt der Standard `main` mit 1080p).
  Ziehen im Browser getestet (beide auf 289°), Tests 6/6, Build grün, Screenshots und Video neu.

- 9.12. 11:36 Drehung auf 144 Ansichten je Farbe verdoppelt (`--spin --steps 144`, 2,5° je Schritt; die 72 alten
  Bilder wurden auf ungerade Nummern umbenannt, nur die geraden neu gerendert). Je 8 MB, `public/sequences` 100 MB.
  Echtes 3D im Browser besprochen und für die Demo verworfen (Nutzer: „für die Demo reicht das").

- 9.12. Jury Pass 8: 7,35 (Karte in `.jury/…/scorecard.md`). Danach zwei Korrekturen: Room-Überschrift blendet am
  Desktop aus, bevor die Bühne loslässt (`--exit-head`); hohe Handys (ab 780 px) stapeln die drei Room-Notizen und
  zeigen Turn/Fold/Set down größer; Haarlinie zwischen Bühne und Textfeld auf kleinen Handys geschlossen.

- 9.12. Ruckeln am echten Handy: Ursache war das Entpacken jedes Filmbilds beim Zeichnen auf dem Haupt-Thread
  (Profil mit 6-facher CPU-Drossel: 5,5 von 7,5 s, 65 Aussetzer über 50 ms). `Sequence` lädt am Handy jetzt Blobs und
  entpackt ±8 Bilder um die aktuelle Stelle vorab per `createImageBitmap(blob)`; danach 0 Aussetzer.
  `createImageBitmap(<img>)` hilft nicht, das entpackt synchron.

## Wenn eine neue Sitzung übernimmt

1. `tail .render/final/render.log` – steht dort `@@ done`, ist der Film fertig. Sonst
   `caffeinate -dims blender/render_final.sh` erneut starten (überspringt fertige Bilder).
2. `blender/publish_final.sh`, dann `npm test && npm run build && npm run screenshots -- --video`.
3. Screenshots in `docs/screenshots/` ansehen, README prüfen, `docs/morning-report.md` schreiben.
