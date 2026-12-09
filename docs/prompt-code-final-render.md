# Prompt für Claude Code (MacBook Pro): Finales Modell, Materialien, Licht

Kopiere alles ab der Linie unten in eine NEUE, lokale Code-Sitzung im Ordner
`~/Code/portfolio-headphone-concept` auf dem MacBook Pro.

---

Projekt: Solune One, ein unbranded Design-Konzept (kein echtes Produkt) für eine Portfolio-Website von Compass Digital Solutions. Lies zuerst README.md, docs/storyboard.md, docs/review.md, assets/reference/README.md und blender/build_scenes.py.

## Regeln
- Arbeite NUR in diesem Ordner. Kein git commit, kein push, kein PR.
- Keine Higgsfield- oder andere Credit-Aufrufe. Bilder und Videos von Higgsfield mache ich separat.
- Mechanik, Drehpunkte, Proportionen und Kamerafahrt aus build_scenes.py sind freigegeben und bleiben exakt gleich. Du ersetzt nur die Low-Poly-Teile durch finale Teile und baust Licht und Material. Nach jeder Änderung am Modell muss `-- --check` (Kollisionstest) weiter ohne Treffer laufen.
- Kein Logo, kein Text, keine Marke am Produkt.

## Ziel
Fotorealistische Renderings mit transparentem Hintergrund, die aussehen wie diese Produktfotos:
- assets/reference/30_s3_start_photo.png (Solo, schräg)
- assets/reference/31_s3_end_photo_fit.png (Room-Modus)
- assets/reference/20_hero_front_v2.png, 21_three_quarter_grille_v2.png, 23_exploded_6parts_v2.png
Die Videos von Seedance (assets/video/) sind verworfen. Das Produkt kommt komplett aus Blender.

## Schritt 0: Setup
1. `npm install`
2. Blender-Version prüfen (README sagt 5.2; mindestens 4.2 wegen Principled BSDF mit Coat und Sheen). Falls nicht installiert: `brew install --cask blender`. ffmpeg prüfen, sonst `brew install ffmpeg`.
3. Cycles-Gerät auf Metal GPU stellen (im Skript setzen, nicht nur in den Preferences) und im Log bestätigen, welche GPU genutzt wird.

## Schritt 1: HDRI
Lade eine Studio-HDRI von Poly Haven (CC0), 4k .exr, z. B. „studio_small_09“ oder eine ähnliche Softbox-Studio-HDRI, nach `blender/hdri/`. Notiere Name, Lizenz und URL in `blender/hdri/SOURCE.md`. Die HDRI liefert nur Spiegelungen; sie ist für die Kamera unsichtbar (Film transparent).

## Schritt 2: Finales Modell in neuem Skript `blender/build_final.py`
Baue auf build_scenes.py auf (importieren oder Funktionen übernehmen), damit Rig, Keyframes und Kamera identisch bleiben. Speichere als `blender/solune_final.blend`.

Teile, alle Kanten mit kleinen Bevels (0,3 bis 0,8 mm), keine harten CG-Kanten, saubere Subdivision:
- Schale: kreideweiß, matt lackiert, sanft gewölbt, feine Trennfuge zum Gitterring.
- Außengitter: gebürstetes Aluminium mit ECHTEN Löchern (Geometry Nodes oder Array + Boolean), konzentrisches Lochmuster, ca. 1 mm Löcher, ca. 2 mm Raster, glatter Rand ohne Löcher. Dahinter dunkles Akustikvlies, damit die Löcher Tiefe haben.
- Marigold-Ring: dünner, leicht erhabener Ring um das Gitter, eloxiertes Metall in Marigold (#F2A20C, siehe src/style.css).
- Polster: Marigold-Strickstoff (#D9731E), weich gerundeter Wulst, leichte Falten an der Innenkante, schwarzes Stoffinneres.
- Bügel und Slider: blasssilbernes gebürstetes Aluminium, Bürstrichtung längs; Unterseite mit cremefarbener Polsterung (Lining #B9B2A8).
- Gabeln und Gelenkknöpfe: Aluminium, Knöpfe mit radialer Bürstung und feiner Fase.
- Gummipads der Basis: mattes dunkelgraues Gummi.
- Innenteile der Explosion (S5): Solo-Treiber, Akku, Room-Treiber realistisch, aber schlicht (dunkle Membran, Metallkorb, Akku mit matter Folie). Keine Beschriftung.

## Materialien (nur Blender-Bordmittel, Principled BSDF)
- Alu gebürstet: Metallic 1, Roughness ca. 0,25 bis 0,3, Anisotropy ca. 0,6 bis 0,8 mit passender Tangente (radial am Gitter und an den Knöpfen, längs am Bügel), feine Noise-Bürstspuren im Normal.
- Lack kreideweiß: Base #E9E4DA, Roughness ca. 0,45, Coat 0,3 mit Coat Roughness 0,2.
- Strickstoff: Sheen ca. 0,6, Sheen Tint passend, prozedurale Webstruktur als Normal/Bump.
- Eloxal Marigold: Metallic 1, Roughness 0,3, Farbe Marigold.
- Farben in Linear, so wie lin() im Blocking.

## Licht und Render
- Weiches großes Hauptlicht von oben links, scharfes Kantenlicht von hinten, schwaches Fülllicht rechts, plus HDRI für die Spiegelungen. Das Licht muss beim hellen UND beim dunklen Hintergrund der Seite funktionieren.
- Cycles, Metal GPU, Denoise (OpenImageDenoise), View Transform AgX, Film transparent, 1920×1080, 24 fps.
- Zusätzlich ein Schatten-Pass (Shadow Catcher unter dem Produkt) als eigene Bildfolge, damit die Seite den Schatten optional darunterlegen kann.
- Kein Leuchten der Ringe, das macht später die Seite per CSS.

## Schritt 3: Drei Testbilder, dann STOPP
Rendere nur diese drei Standbilder (je 256 Samples):
1. Solo, erstes Bild von S3 (Pose von blender/keyframes/k2) – Vergleich mit 30_s3_start_photo.png
2. Room-Modus, letztes Bild von S3 (k3) – Vergleich mit 31_s3_end_photo_fit.png
3. Explosion S5, Mitte – Vergleich mit 23_exploded_6parts_v2.png

Speichere je: PNG mit Alpha in `docs/screenshots/final_test_N.png` und ein Vergleichsbild `final_test_N_compare.png` (links Render auf #F5F5F7, Mitte Render auf #101012, rechts das Referenzfoto).
Miss die Renderzeit pro Bild und rechne hoch, wie lange der ganze Film (S1–S4: 22 s, S5: 6 s, S5M: 6 s, also ca. 816 Bilder) braucht.
Dann STOPP und berichte: Pfade der Bilder, Renderzeit, Hochrechnung, was du am Material noch verbessern würdest. Rendere den Film erst nach meiner Freigabe.

## Danach (erst nach Freigabe)
- Ganzer Film über Nacht mit `caffeinate -dims`, PNG mit Alpha nach `.render/final/<szene>/`, fortsetzbar (fertige Bilder überspringen).
- Danach mit render.sh die WebP-Folgen (12 fps, mit Alpha) für `public/sequences/` erzeugen und die Platzhalter ersetzen.
