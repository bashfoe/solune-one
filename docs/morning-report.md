# Morgenbericht – Solune One, Nacht vom 8. auf den 9. Dezember 2026

Die Seite läuft mit den scharfen 4K-Renderings und dem neuen Design „Sol → Lune". Tests (6/6) und Build
sind grün, keine Konsolenfehler. Kein git commit, kein push, keine Credit-Aufrufe, nichts außerhalb des
Ordners angefasst.

## So startest du die Seite

```bash
npm run dev
```

oder der fertige Build:

```bash
npm run build && npm run preview
```

## Was in dieser Nacht dazukam

1. **Schärfe.** Der ganze Film wurde in 3840×2160 neu gerendert (817 Bilder, 512 Samples, fertig 02:21) und
   läuft am Desktop als 2560×1440 mit 24 Bildern je Sekunde. Am Handy bleibt der leichte Satz mit 1280 px.
2. **Ruckeln.** 24 statt 12 Bilder je Sekunde, dazu Überblendung zwischen zwei Bildern beim Scrollen und ein
   hartes Einzelbild im Stand. Gemessen: 60 fps, schlechtestes Bild 17 ms.
3. **Design.** Die Reise beginnt auf Marigold mit einer Sonnenscheibe und endet in Graphit: die Nacht wächst
   als Scheibe ins Bild, dahinter Mond und Klangringe. Dazu Auftakt-Animation der Wortmarke, große Kennzahlen
   in Solo, Laufband, nummerierte Explosionsansicht, Farb-Diptychon (Graphit und Chalk, eigens gerendert),
   Datenblatt, gestaltete 404-Seite, Nav mit Positionsanzeige.
4. **Vier Jury-Durchgänge** mit jeweils neuem, blindem Kritiker: 6,9 → 7,05 → 7,2 → 7,5. Nach jedem wurden
   die wichtigsten Punkte behoben; der Stand nach dem vierten ist nicht noch einmal bewertet.

## Wo was liegt

| Was | Wo |
|---|---|
| Modell, Material, Licht (Skript), Ergebnisdatei | `blender/build_final.py`, `blender/solune_final.blend` |
| Film 4K, PNG mit Alpha | `.render/final4k/{main,s5,s5m}/` (2,3 GB) |
| Film 1080p und Schatten-Pass | `.render/final/` (773 MB) |
| Website-Bildfolgen | `public/sequences/{main,s5}` (2560×1440), `{main-m,s5m}` (Handy), `manifest.json` |
| Farbvarianten, Nahaufnahmen | `public/reference/colour_*.webp`, `final_*.webp` |
| Seite | `index.html`, `404.html`, `src/style.css`, `src/main.ts`, `src/sequence.ts`, `vite.config.ts` |
| Skripte | `blender/render_final.sh`, `render_4k.sh`, `publish_final.sh`, `compare.sh` |
| Screenshots (22 je Ansicht, reduzierte Bewegung) und Scroll-Video | `docs/screenshots/`, `docs/preview-scroll.mp4` |
| Jury-Karten mit Belegen | `.jury/127.0.0.1-4400/scorecard.md` (aktuell), `scorecard-1..3.md` |
| Protokoll | `docs/overnight-log.md` |

Mechanik, Drehpunkte, Proportionen, Timings und Kamera sind unverändert aus `build_scenes.py`. Am Modell
wurde seit dem letzten sauberen `--check` nichts geändert; neu ist nur die Farbvariante Graphit (anderes
Material, gleiche Geometrie).

## Zahlen

- Cycles auf Metal, 512 Samples, Rauschgrenze 0,005, OIDN, AgX, transparent. 4K: rund 14 s je Bild,
  zwei Durchgänge, zusammen etwa 3,5 Stunden.
- `public/sequences`: 79 MB (main 57, s5 8,5, main-m 11, s5m 2,6). Ein Desktop-Besuch lädt bis zu 66 MB,
  ein Handy-Besuch bis zu 14 MB. `dist`: 101 MB.
- Gedrosseltes Handy: LCP 1020 ms, CLS 0,001, 60 fps. 0 schwere axe-Fehler, kein Überlauf, Audit 0 FAIL.

## Qualität, ehrlich

Gut: Das Produkt ist jetzt auch auf Retina gestochen scharf, die Seite hat eine eigene Idee, die Farbe,
Typo und Bewegung zusammenhält, und sie besteht die Messungen. Der Kritiker liest die Idee richtig, ohne
sie erklärt zu bekommen.

Zur 5.000-Euro-Frage: Das Niveau (Kritiker 7,5; Sites of the Day liegen bei der echten Jury um 7,2 bis 7,6,
der Kritiker bewertet strenger) entspricht einer hochwertigen Produkt-Landingpage, wie Studios sie in dieser
Preisklasse abliefern. Belegen kann ich den Preis nicht; er hängt an Kunde, Inhalt und Umfang, nicht nur
am Aussehen. Schwächer als bei einer echten Auftragsarbeit: Es ist eine einzige Seite, das Produkt ist ein
Konzept, und es gibt keine echten Fotos oder Texte eines Kunden.

Bekannte Schwächen: 66 MB am Desktop sind viel für langsame Leitungen. Die Scrollstrecke ist lang
(rund 18.000 px). Am Handy bleibt in Solo und Turn unter dem Text ein Drittel des Bildschirms leer.

## Nachtrag 9. Dezember: Paket 1

Room-Notizen hängen jetzt mit Linien am Lautsprecher, Solo und Turn stehen am Desktop unten links, Handy-Turn
ist größer, die Seite ist ein Fünftel kürzer (14.479 statt 18.349 px). Der fünfte blinde Durchgang ergab
wieder 7,5: Die behobenen Punkte fehlen auf seiner Liste, dafür nennt er andere (siehe Karte). Die Punkte 3
bis 5 der Liste unten sind damit erledigt, außer den Handy-Leerflächen in Room und Inside.

## Nachtrag 9. Dezember: Paket 2 und Orange

Der Grund oben ist jetzt ein sattes Orange (#f55d0a) statt Gelb. Nach Room gibt es den Abschnitt „The joint":
drei Punkte zum Gelenk, daneben dreht man den Kopfhörer selbst (Ziehen, Regler oder Pfeiltasten, rastet ein).
Sechster blinder Durchgang: 7,4. Die letzten drei Werte (7,5 / 7,5 / 7,4) liegen in der Streuung zwischen
Kritikern; das Ziehen fließt nicht ein, weil er nur Standbilder sieht. Größter offener Punkt laut Karte:
die Explosionsansicht (links leer, Akku und Treiber wirken grob) – das hieße neu modellieren und rendern.

## Nachtrag 9. Dezember: Explosionsansicht

Akku und Treiber sind detaillierter modelliert (Zelle mit Platine und Stecker, heller Treiberkorb mit
Marigold-Ring), Inside ist neu gerendert und eingebaut. Die Überschrift bleibt am Desktop stehen, alle sechs
Teile sind über die volle Breite beschriftet. Kollisionstest sauber. Dieser Stand ist nicht neu bewertet.

## Nachtrag 9. Dezember: 360 Grad, Specs, Handy

Beide Farben lassen sich per Ziehen oder Pfeiltasten rundherum drehen (144 gerenderte Ansichten je Farbe,
fertig 11:36, zusammen 16 MB). Specs sind ein neues 12-Spalten-Raster mit wechselnden Farben. Am Handy
erscheinen die Room-Notizen einzeln, und die Bildfolge ist 1600×900 (15 MB). `public/sequences` jetzt 100 MB. Tests 6/6, Build grün. Dieser Stand ist nicht neu bewertet.

## Offen, nach Wichtigkeit

1. **Echtes Handy testen.** Alles Mobile ist nur im emulierten, gedrosselten Chrome geprüft.
2. **Desktop-Gewicht.** Wenn 66 MB zu viel sind: `F=.render/final4k SCENES="main s5" W=1920 H=1080 blender/publish_final.sh`
   (rund 42 MB) oder `Q=68`. Besser wäre ein Video-Codec mit Alpha, das wäre ein eigener Umbau.
3. **Handy: leeres Drittel** in Solo und Turn füllen (Text an den unteren Rand oder Bühne größer).
4. **Solo-Text** läuft beim Einblenden über den Scheibenrand; Spalte schmaler machen.
5. **Room-Karten** sind schlichte runde Kästen; mit Linien ans Produkt binden wie in Inside.
6. **Vor dem Veröffentlichen:** `og:image` braucht eine absolute URL, dazu canonical, robots.txt, sitemap
   (bewusst weggelassen, die Seite steht auf noindex).
7. **Speicher:** `.render/` belegt gut 3 GB und kann weg, sobald die Bilder nicht mehr neu veröffentlicht
   werden sollen.
