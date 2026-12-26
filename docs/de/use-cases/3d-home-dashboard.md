# Von Deiner Wohnung zum interaktiven 3D-Dashboard

Diese Seite beschreibt den ganzen Weg von „ich habe eine Wohnung und einen Garten" bis zu einem Home-Assistant-Dashboard, das beides als 3D-Modell zeigt — mit Lichtern, Türen, Rollläden, Sensoren und Pflanzen im Live-Zustand.

!!! warning "Der Weg zum Modell ist gebaut, die Card nicht"
    Die Schritte 1 bis 4 funktionieren heute: Die Skills `ha-home-describe`, `ha-home-model-generate` und `ha-home-model-check` — oder `ha-home-solution` als einziger Einstieg — bringen Dich vom Interview zu einem geprüften `.glb`. Die Card `home-3d-view` existiert noch **nicht**, die Schritte 5 bis 7 beschreiben also, was spezifiziert ist, nicht was Du tun kannst: Bis die Card gebaut ist, kannst Du das Modell in den Viewern unter [Das Modell selbst testen und ansehen](#das-modell-selbst-testen-und-ansehen) öffnen, aber nicht als Live-Dashboard. Die Specs sind Entwürfe; Zahlen und Dateiformate können sich noch ändern.

## Was Du am Ende hast

- Eine Dashboard-Card, die Deine Wohnung als Puppenhaus zeigt: Wände, Räume, Türen, Fenster, Möbel und Pflanzen in 3D, auf einer oder mehreren Etagen.
- Entitäten dort, wo sie wirklich sind — die Deckenlampe leuchtet im Wohnzimmer, der Rollladen bewegt sich an seinem Fenster, die Temperatur steht als Label im Schlafzimmer, die Monstera zeigt, wann sie Wasser braucht.
- Direkte Bedienung: Tippe eine Lampe an, um sie zu schalten, tippe einen Sensor an für seine Details. Schlösser, Alarmanlagen und Garagentore öffnen beim Antippen den Detail-Dialog, statt zu schalten.
- Optional den Garten als zweites Modell neben dem Haus, mit Rasen, Beeten, Zäunen, dem Bewässerungsventil und dem Mähroboter.

## Der Prozess im Überblick

```mermaid
flowchart TD
    you(["You know your home"]) --> interview["1 · Interview<br/>skill asks, you answer"]
    interview --> desc[("Description<br/>name.dwelling.json<br/>name.garden.json")]
    desc --> plan["2 · Plan drawing<br/>you confirm each floor"]
    plan --> gen["3 · Generator"]
    gen --> glb[("Model files<br/>.glb")]
    glb --> check["4 · Checker"]
    check --> ha["5 · Copy to Home Assistant<br/>config/www"]
    ha --> card["6 · Add the card<br/>to a dashboard"]
    card --> place["7 · Place entities<br/>in the card editor"]
    place --> done(["Interactive 3D dashboard"])
    desc -. "edit and regenerate" .-> gen
```

Vier Dinge tragen den Prozess. Jedes hat seine eigene Spec:

| Baustein | Was es ist | Spec |
| --- | --- | --- |
| Beschreibung | Eine JSON-Datei mit allem, was über die Wohnung bekannt ist: Räume, Maße, Öffnungen, Pflanzen | `ha/lovelace-3d-home-description` |
| Interview, Generator, Prüfer | Der Skill, der fragt, und die Skripte, die das Modell bauen und verifizieren | `ha/lovelace-3d-home-model-generation` |
| Modell | Die `.glb`-Datei mit benannten, selbstbeschreibenden Teilen | `ha/lovelace-3d-home-model` |
| Card | Die Lovelace-Card, die das Modell rendert und an Entitäten bindet | `ha/lovelace-3d-home-view` |

## Was es gibt und was fehlt

Der Weg braucht vier Teile. Drei existieren; das vierte ist das größte.

1. **Beschreibungs-Schema und Validator** — existieren in `scripts/home3d/`. Jede Beschreibung wird validiert, bevor etwas gezeichnet oder erzeugt wird.
2. **Generator, Prüfer und Planzeichnung** — existieren im selben Paket, allein auf der Python-Standardbibliothek geschrieben. Der Generator liest eine Beschreibung und schreibt ein `.glb`; der Prüfer liest ein beliebiges `.glb` und berichtet Regel für Regel, ob es die Modell-Spec erfüllt. Getestet sind sie an zwei ausgedachten Beispielen — einem Haus mit zwei Etagen und einem Garten —, deren Modelle den Khronos-Validator bestehen; eine echte Wohnung ist noch nicht durchgelaufen.
3. **Skills** — `ha-home-describe` führt das Interview, schreibt die Beschreibung und zeichnet die Pläne; `ha-home-model-generate` und `ha-home-model-check` rufen die Skripte auf; `ha-home-solution` ist der Einstieg, der den passenden auswählt.
4. **Die Card** — `home-3d-view`, eine TypeScript-Card auf Basis von Lit und three.js mit eigenem Platzierungs-Editor, ist **nicht gebaut**. Ohne sie existieren die Modelldateien, aber kein Dashboard zeigt sie an.

Du kannst die Skripte auch ohne die Skills ausführen:

```bash
python3 scripts/home3d validate my-home.dwelling.json   # Beschreibung prüfen
python3 scripts/home3d plan my-home.dwelling.json       # eine Planzeichnung (SVG) je Etage
python3 scripts/home3d generate my-home.dwelling.json   # schreibt my-home.dwelling.glb
python3 scripts/home3d check my-home.dwelling.glb       # Bericht Regel für Regel
```

## Schritt für Schritt

### 1. Das Interview

Du startest den Skill und beantwortest Fragen zu Deiner Wohnung, eine nach der anderen, in Deiner Sprache. Koordinaten gibst Du nie ein; der Skill berechnet sie aus dem, was Du sagst.

Die Reihenfolge für eine Wohnung:

1. **Umfang** — Haus, Garten oder beides; welche Etagen. Du kannst mit einer Etage beginnen und später erweitern.
2. **Bezugspunkt und Norden** — eine feste Ecke des Gebäudes und wo Norden ist.
3. **Etagen** — Name und Reihenfolge der Stockwerke.
4. **Räume** — pro Etage: Form, lichte Maße zwischen den Wänden und wie die Räume aneinandergrenzen („die Küche liegt östlich vom Wohnzimmer und teilt dessen Wand").
5. **Höhen** — Deckenhöhe pro Etage oder pro Raum, wo sie abweicht.
6. **Türen, Fenster, Rollläden** — an welcher Wand, wie weit von der Ecke, wie breit, in welche Richtung eine Tür öffnet.
7. **Treppen**, dann **Möbel** — Möbel nur, wenn Du sie willst.
8. **Beete und Pflanzen** — Töpfe, Pflanzkästen, Hochbeete und was wo wächst, mit grober Höhe und Breite.
9. **Markierte Punkte** — wo Lampen, Sensoren und Wasserauslässe sitzen.
10. **Home-Assistant-Kennungen** — zuletzt und optional.

Für einen Garten fragt der Skill nach dem Grundstück und seiner Bezugsecke, wo das Haus darauf steht, den Zonen (Rasen, Terrasse, Beete, Einfahrt, Teich), Zäunen, Hecken und Toren, dann nach Beeten und Pflanzen, Wasserauslässen und Nebengebäuden.

**Wenn Du einen Grundriss hast**, übergib stattdessen ihn: einen Scan, ein Foto oder ein PDF. Der Skill liest daraus die Räume, ihre gedruckten Maße, Wanddicken, Türen und Fenster, entwirft die Beschreibung in einem Durchgang und zeigt Dir die Planzeichnung zum Bestätigen. Danach fragt er nur, was der Plan nicht zeigt — wofür jeder Raum genutzt wird, Raumhöhen, was seither umgebaut wurde. Gedruckte Maße gelten als gemessen; alles, was per Maßstab aus der Zeichnung abgegriffen ist, wird als angenommen markiert. Der Plan bleibt auf Deinem Rechner, und Namen oder Adressen, die darauf stehen, werden nicht übernommen. Was das Format noch nicht ausdrücken kann, etwa Dachschrägen, wird benannt statt weggelassen. Dieser Weg wurde bisher an einem gescannten Bauplan erprobt; prüfe die Zeichnung sorgfältig.

Drei Regeln schützen Dich im Interview:

- **Keine erfundenen Zahlen.** Kennst Du ein Maß nicht, nimmt der Skill einen Standardwert oder Deine Schätzung und markiert den Wert als angenommen. Er gibt nie eine Schätzung als Messung aus.
- **Widersprüche kommen zu Dir zurück.** Räume, die sich überlappen, eine Lücke, die keine Wand erklärt, ein Fenster, das breiter ist als seine Wand — der Skill fragt nach, statt stillschweigend anzupassen.
- **Du kannst jederzeit aufhören.** Nach jedem bestätigten Schritt werden die Antworten in die Beschreibungsdatei geschrieben, und das Interview setzt später aus dieser Datei fort.

### 2. Die Beschreibung und die Planzeichnung

Das Interview erzeugt die **Beschreibung**: eine JSON-Datei für die Wohnung, eine eigene für den Garten. Sie ist die einzige Quelle der Wahrheit. Der Generator liest nichts anderes, und Du kannst sie öffnen, eine Zahl korrigieren und neu erzeugen.

Nach jeder Etage zeigt Dir der Skill eine **Planzeichnung** — eine Draufsicht mit Raumnamen, Maßen, Flächen, Türen und Fenstern, angenommene Werte sichtbar markiert. Es wird nichts in 3D erzeugt, bevor Du die Zeichnung bestätigt hast. Das ist der günstige Moment, eine falsche Wand zu bemerken.

### 3. Das Modell erzeugen

Der Generator macht aus jeder Beschreibung eine `.glb`-Datei. Er läuft lokal, ohne Netzwerkzugriff, und erzeugt aus derselben Beschreibung immer dieselbe Datei.

- Wände ergeben sich aus den Raum-Umrissen; Türen und Fenster werden in sie eingeschnitten.
- Jedes Teil bekommt einen festen Namen, abgeleitet aus seinem Schlüssel in der Beschreibung — `room_living`, `door_living_kitchen`, `plant_monstera`. Auf diese Namen bezieht sich die Card.
- Türen, Fenster und Rollläden tragen, wie sie sich bewegen, sodass die Card sie ohne weitere Angaben animieren kann.
- Möbel und Pflanzen stammen aus einem kleinen Katalog einfacher Formen. Das Ergebnis ist stilisiert, nicht fotorealistisch.

### 4. Prüfen

Der Prüfer untersucht jede erzeugte Datei gegen die Modell-Spec und schreibt einen Bericht. Jede Regel wird als bestanden, nicht bestanden oder **nicht geprüft** gemeldet — Letzteres für Regeln, die kein Programm entscheiden kann, etwa ob das Modell zum realen Gebäude passt. Eine Datei, die durchfällt, wird nicht als nutzbar übergeben.

Du erhältst pro Modell: die Beschreibung, das `.glb`, den Prüfbericht, die Planzeichnungen und ein Konfigurations-Snippet für die Card.

Wenn Du das Modell mit eigenen Augen sehen willst, bevor es in die Nähe von Home Assistant kommt, lies [Das Modell selbst testen und ansehen](#das-modell-selbst-testen-und-ansehen).

### 5. Die Dateien in Home Assistant bringen

Kopiere die `.glb`-Dateien in den Ordner `www` Deiner Home-Assistant-Konfiguration. Sie sind dann unter `/local/…` erreichbar.

!!! danger "Dateien unter `/local/` sind nicht durch die Anmeldung geschützt"
    Home Assistant liefert den Ordner `www` ohne Authentifizierung aus. Ein Modell, das Entitäts-, Bereichs- oder Etagen-Kennungen enthält, verrät jedem, der die URL kennt, welche Geräte existieren und wo sie sind. Ist Deine Instanz von außen erreichbar, erzeuge das Modell entweder ohne Kennungen und binde die Entitäten stattdessen in der Card, oder bedenke das bei der Wahl des Dateinamens.

Installiere die Card einmalig als Dashboard-Ressource. Du kompilierst nichts; die Card kommt als fertige Datei.

### 6. Die Card hinzufügen

Füge die Card einem Dashboard hinzu und setze das Snippet aus der Übergabe ein. In der kürzesten Form nennt es die Modelldatei; mit Garten nennt es beide:

```yaml
type: custom:home-3d-view
models:
  house:
    url: /local/home/apartment.dwelling.glb
  garden:
    url: /local/home/apartment.garden.glb
```

Ab hier ist das Modell sichtbar: Du kannst es drehen, Etagen umschalten und die Wände absenken, um in die Räume zu schauen.

### 7. Entitäten platzieren

Wie viel noch zu tun bleibt, hängt davon ab, was Du dem Interview gegeben hast:

- **Mit Kennungen im Modell** sind die Räume bereits mit ihren Home-Assistant-Bereichen verbunden, und Türen, Fenster, Rollläden, Pflanzen und markierte Punkte, die eine Entität tragen, erscheinen von selbst.
- **Ohne Kennungen** ordnest Du sie im Editor der Card zu.

In beiden Fällen platzierst Du alles Weitere im Editor: Entität wählen, die Stelle in der 3D-Ansicht anklicken, die Darstellung wählen — ein Marker, ein Label mit Wert, ein Licht, das leuchtet, oder ein Teil des Modells, das sich bewegt. Platzierungen liegen in der Konfiguration der Card, wie jede andere Card-Einstellung.

## Das Modell selbst testen und ansehen

Ein `.glb` ist eine normale glTF-2.0-Datei. Du brauchst weder Home Assistant noch die Card, um es zu öffnen — jedes glTF-Werkzeug kann das. Damit bekommst Du neben dem Prüfbericht einen zweiten, unabhängigen Blick auf das, was der Generator erzeugt hat.

### Open-Source-Werkzeuge

| Werkzeug | Art | Lizenz | Gut für |
| --- | --- | --- | --- |
| [Khronos glTF Validator](https://github.khronos.org/glTF-Validator) | Webseite, Drag-and-drop | Apache-2.0 | Die Referenzprüfung: Ist das eine gültige glTF-Datei? Laut README arbeitet die Seite vollständig im Browser, ohne Verarbeitung auf einem Server |
| [glTF Viewer](https://gltf-viewer.donmccurdy.com/) | Webseite, Drag-and-drop | MIT | Ein schneller Blick. Er rendert mit three.js — demselben Loader, den die Card nutzt —, also ist das, was Du hier siehst, nah an dem, was die Card bekommt |
| [three.js editor](https://threejs.org/editor/) | Webseite, File → Import | MIT | Den Teilebaum mit jedem Node-Namen und die Metadaten jedes Teils im Feld „User data" |
| [Khronos glTF Sample Viewer](https://github.khronos.org/glTF-Sample-Viewer-Release/) | Webseite, Drag-and-drop | Apache-2.0 | Ein zweiter Renderer, um auszuschließen, dass etwas nur in three.js richtig aussieht |
| [Blender](https://www.blender.org/) | Desktop-Anwendung | GNU GPL | Abstände messen, Türen um ihr Band bewegen, Metadaten als Custom Properties ansehen |
| [F3D](https://f3d.app) | Desktop-Anwendung | BSD-3-Clause | Ein schneller lokaler Viewer, wenn Du nur schauen willst |
| [glTF Transform CLI](https://gltf-transform.dev/cli) | Kommandozeile (Node.js) | MIT | Zahlen: `inspect` listet Szenen, Meshes, Materialien und Größen; `validate` führt den Khronos-Validator aus |

!!! note "Modelle mit Kennungen: lieber ein lokales Werkzeug"
    Für ein Modell, das Entitäts-, Bereichs- oder Etagen-Kennungen trägt, nimm Blender, F3D oder die Kommandozeile. Von den Webseiten oben sagt nur das README des Khronos-Validators, dass nichts den Browser verlässt; für die anderen wurde das für diese Seite nicht geprüft.

### Was Du testen solltest

Geh die Punkte der Reihe nach durch. Die ersten drei dauern eine Minute und fangen die meisten Probleme ab.

1. **Lädt es?** Zieh die Datei in den glTF Viewer. Du solltest Deine Räume schräg von oben sehen, richtig herum, ohne dass etwas fehlt oder weit abseits vom Rest liegt.
2. **Ist es gültig?** Zieh es in den Khronos glTF Validator oder prüfe lokal:

    ```bash
    npx @gltf-transform/cli validate apartment.dwelling.glb
    ```

    Das Ergebnis sollte keine Fehler zeigen. Der Prüfbericht des Generators sagt dasselbe, wenn der Validator bei seinem Lauf verfügbar war; steht dort „nicht ausgeführt", mach diesen Schritt selbst.
3. **Sind die Teile benannt?** Importiere die Datei im three.js editor und öffne den Outliner. Ganz oben solltest Du `home` finden, darunter ein `floor_…` pro Stockwerk und unter jeder Etage ihre `room_…`- und `wall_…`-Nodes, mit `door_…` und `window_…` unter ihren Wänden. Jeder Name kommt aus einem Schlüssel Deiner Beschreibung — fehlt hier ein Raum, fehlt er in der Beschreibung.
4. **Sind die Metadaten da?** Wähle im three.js editor ein Teil aus und schau in „User data", oder wähle es in Blender aus und öffne die Custom Properties. Eine Etage zeigt `level` und `height`, eine Tür ihr `motion`, eine Pflanze `form`, `height` und `spread`. Hast Du Kennungen angegeben, stehen sie ebenfalls hier.
5. **Stimmen die Maße?** Miss in Blender einen Raum, den Du kennst. Das Modell ist in Metern, und die Innenflächen eines Raums sind die Maße, die Du im Interview genannt hast.
6. **Drehen Türen und Fenster dort, wo sie sollen?** Wähle in Blender oder im three.js editor eine Tür aus und drehe sie um ihre senkrechte Achse. Sie muss um ihre Bandkante schwingen und in den Raum, den Du genannt hast, ohne durch die Wand zu gehen.
7. **Ist es klein genug?** Lass die Kommandozeile zählen:

    ```bash
    npx @gltf-transform/cli inspect apartment.dwelling.glb
    ```

    In der Tabelle `MESHES` ist die Spalte `glPrimitives` die Dreieckszahl pro Mesh. Vergleiche Dreiecke, Materialien und Dateigröße mit dem Budget der Modell-Spec — zum Zeitpunkt des Schreibens 150 000 Dreiecke, 50 Materialien und 25 MB, alle vorläufig. Der Prüfbericht führt dieselben Größen auf.

### Was diese Werkzeuge nicht zeigen können

Keines davon kennt Home Assistant. Du siehst Geometrie, Namen und Metadaten — keinen Live-Zustand, keine platzierten Entitäten, keine abgesenkten Wände und keinen Etagen-Umschalter. Ein Modell, das alle Tests oben besteht, ist eine korrekte Datei; ob sich das Dashboard richtig anfühlt, entscheidet sich in der Card.

Schlägt ein Test fehl, repariere nicht das `.glb`. Korrigiere die Beschreibung — oder setze das Interview fort — und erzeuge neu.

## Was das Dashboard im Betrieb tut

- **Live-Zustand** — Lampen leuchten in ihrer Farbe und Helligkeit, Türen und Rollläden folgen ihrem Zustand, Sensorwerte aktualisieren sich an Ort und Stelle.
- **Interaktion** — Tippen, Halten und Doppeltippen funktionieren wie bei anderen Cards und lassen sich pro Platzierung konfigurieren.
- **Etagen und Fokus** — ein Etagen-Umschalter, ein Tipp auf einen Raum, um ihn zu fokussieren, und gespeicherte Kamera-Ansichten.
- **Ebenen** — Licht, Klima, Sicherheit, Behänge und Pflanzen ein- oder ausblenden, damit eine volle Wohnung lesbar bleibt.
- **Auffälligkeit** — Entitäten in einem Zustand, der Dich braucht, etwa ein offenes Fenster oder eine Pflanze, die gegossen werden muss, heben sich ab.

## Im Alltag

- **Zuhause hat sich etwas geändert** — eine Wand wurde versetzt, eine Pflanze umgetopft. Bearbeite die Beschreibung oder setze das Interview fort, erzeuge neu und kopiere die Datei erneut. Die Schlüssel bleiben gleich, also zeigen die Platzierungen in der Card weiter auf die richtigen Teile.
- **Ein Maß war falsch** — korrigiere die Zahl in der Beschreibung und erzeuge neu. Türen und Fenster bleiben auf ihrer Wand, weil sie entlang der Wand positioniert sind, nicht über Koordinaten.
- **Du willst später mehr Detail** — beginne mit einer Etage ohne Möbel und ergänze den Rest, wenn Du ihn brauchst.

## Pflanzen und Kamerplanter

Pflanzen sind im Modell eigene Elemente, drinnen wie im Garten. Jede Pflanze und jedes Beet lässt sich an die eine Entität binden, die dafür steht. Bei einer Pflanzenverwaltungs-Integration wie Kamerplanter, in der jede Pflanze ein Gerät mit mehreren Sensoren ist, werden die weiteren Werte — Wachstumsphase, Tage bis zum Gießen — wie jede andere Entität neben die Pflanze gesetzt.

Eines ist noch nicht spezifiziert: Eine Pflanze wird in der Größe gezeigt, mit der sie beschrieben wurde. Sie wächst nicht mit ihrer Phase und ändert sich nicht mit der Jahreszeit.

## Grenzen der ersten Version

- Nur gerade Wände; keine gekrümmten Wände, Dachschrägen oder Split-Level.
- Ein Garten besteht aus ebenen Zonen, optional gestuft; keine Hänge.
- Gewendelte Treppen und Wendeltreppen werden durch einen geraden Lauf angenähert.
- Flächige Farben statt Texturen.
- Alle Performance-Budgets und Standardmaße sind vorläufig, bis eine Card und ein reales Modell gemessen wurden.

## Specs

- `spec/ha/lovelace-3d-home-view`
- `spec/ha/lovelace-3d-home-model`
- `spec/ha/lovelace-3d-home-description`
- `spec/ha/lovelace-3d-home-model-generation`

Verwandter Anwendungsfall: [Ein Lovelace-Frontend bauen](lovelace-frontend.md), der beschreibt, wie Custom Cards allgemein gebaut werden.
