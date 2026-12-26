# HA-Dashboard: 3D-Wohnungsmodell (Aufbau des glTF-Assets)

Status: draft

## Kontext

Die 3D-Wohnungsansicht (`ha/lovelace-3d-home-view`) rendert eine Wohnung aus einer glTF-Datei und adressiert alles darin — Etagen, Räume, Wände, Türen — über Node-Namen. Jene Spec endet bei „eine Modelldatei existiert" und lässt deren inneren Aufbau offen. In der Praxis entscheidet der Aufbau darüber, wie viel Arbeit der Nutzer nach dem Export hat: Ein Modell, das nur *ladbar* ist, zwingt den Nutzer, der Card Node für Node mitzuteilen, was eine Etage ist, was eine Wand und wo das Scharnier einer Tür sitzt. Ein Modell, das *sich selbst beschreibt*, lässt sich ins Dashboard legen und ist sofort nutzbar.

Diese Spec definiert dieses selbstbeschreibende Modell: den Container, das Koordinatensystem, die Node-Hierarchie, die Namenskonvention, die Metadaten eines Nodes, die Geometrie-Regeln, von denen die Puppenhaus-Darstellung abhängt, und die Prüfungen, die entscheiden, ob eine Datei konform ist. Sie ist der Kontrakt zwischen dem, was das Modell erzeugt — ein Modellierwerkzeug mit Export-Rezept, ein Generator-Skript, ein Skill — und der Card, die es konsumiert.

Herkunft der Inhalte: Die glTF-Regeln (Einheiten, Achsen, Namen, `extras`, der Binär-Container) wurden am 2026-12-25 aus der glTF-2.0-Spezifikation von Khronos gelesen (`[R1]`). Das Loader-Verhalten, das die Namenskonvention prägt (Bereinigung von Namen, Umbenennung von Duplikaten, `extras` wird zu `userData`, die Liste unterstützter Extensions), wurde am selben Tag aus den three.js-Quellen gelesen (`[R2]`, `[R3]`), weil three.js der Renderer ist, den `ha/lovelace-3d-home-view` §L vorschreibt. Die Aussage, dass Bereichs-Kennungen von Home Assistant generiert werden, stammt aus der Developer-Doku (`[R4]`). Hierarchie, Rollen-Vokabular, Metadaten-Schlüssel und Konformitätsstufen sind **Design-Entscheidungen dieser Spec**. Ein Generator und ein Prüfer existieren in `scripts/home3d/`; die zwei Beispielmodelle, die ihre Tests bauen, bestehen den Prüfer und den Khronos glTF Validator (belegt: `tests/home3d/`, Lauf vom 2026-12-25). Keine echte Wohnung wurde modelliert und keine Card rendert ein Modell, der Kontrakt wurde also nicht durchgängig erprobt — siehe Offene Fragen.

Abgrenzung: Wie das Modell gerendert wird, wie Platzierungen gespeichert werden und welche Technik es rendert, gehört `ha/lovelace-3d-home-view`; das Verbot von Draco- und Basis-Decodern jener Spec (§L) gilt für das Modell und wird hier referenziert. Das Modell-Budget gehört dieser Spec (§H); die eigenen Rendering-Budgets der Card bleiben in §I jener Spec. Wie ein bestimmtes Werkzeug eine konforme Datei erzeugt, ist nicht abgedeckt — diese Spec sagt, wie die Datei aussehen muss, nicht, wie man sie herstellt.

Leser: Autoren von Modell-Generatoren und Export-Rezepten, Autoren des Loaders der Card und Reviewer, die eine Modelldatei an den Akzeptanzkriterien prüfen.

Quality-Scale-Marker: 3D-Modell-Assets sind **nicht Teil der HA-Quality-Scale**.

## Ziele

- Ein Modell in der 3D-Wohnungsansicht ohne Konfiguration pro Node nutzbar machen: Etagen, Räume, Wände und bewegliche Teile werden allein aus der Datei erkannt
- Platzierungen über Neuexporte hinweg stabil halten, indem das Koordinatensystem festgelegt und Node-Namen zum dauerhaften Schlüssel gemacht werden
- Ein Modell seine Home-Assistant-Bindungen (Etage, Bereich, optional Entität) tragen lassen, wenn es für eine Installation gebaut ist, und portabel halten, wenn nicht
- Die Geometrie so formen, dass die Puppenhaus-Darstellung funktioniert: Wände, die sich pro Segment wegschneiden lassen, Decken, die sich ausblenden lassen, Türen, die um ihr Scharnier schwingen, Räume, die sich tönen lassen
- Pflanzen und den Garten mit demselben Kontrakt abdecken — Pflanzen drinnen und draußen als eigene Elemente, den Garten als eigene Datei —, damit Pflanzen- und Bewässerungsdaten dort erscheinen, wo die Pflanze steht
- Konformität mechanisch prüfbar machen, damit ein Generator oder ein Reviewer ein Ja oder Nein erhält

## Nicht-Ziele

- Modelliertechnik, Werkzeugwahl und Export-Rezepte für bestimmte Werkzeuge — eine offene Frage, hier nicht spezifiziert
- Der Generator und das Interview, die das Modell erzeugen — spezifiziert in `ha/lovelace-3d-home-model-generation`; diese Spec ist das Ziel, gegen das sie schreiben
- Rendering, Kamera, Platzierungen und die Card-Konfiguration — gehören `ha/lovelace-3d-home-view`
- Vorgaben zur visuellen Qualität (Stil, Texturierung, Detailgrad über die Budgets hinaus)
- Nachbargebäude und Geländerelief — ein Modell darf sie als reine Dekoration enthalten, der Kontrakt beschreibt sie nicht; der Garten selbst ist in §J abgedeckt
- Ein allgemeines Gebäudeinformations-Format — die Metadaten decken ab, was das Dashboard braucht, und nicht mehr

## Anforderungen

### A. Container und Szene

- **MUSS [MUST]** ein glTF-2.0-Asset im binären `.glb`-Container sein, mit jedem Buffer und jedem Bild in der Datei gespeichert — keine externen URIs; die Card lädt eine URL [R1]
- **MUSS [MUST]** genau eine Szene enthalten und sie als Default-Szene benennen
- **MUSS [MUST]** Meter für alle Längen und `+Y` als oben verwenden, wie glTF es definiert [R1]; das Modell ist im realen Maßstab, eine Einheit ist ein Meter
- **MUSS [MUST]** genau einen Wurzel-Node in der Szene haben, benannt nach der Art des Modells — `home` für eine Wohnung, `garden` für einen Garten (§J) —, unter dem alle anderen Nodes hängen
- **MUSS [MUST]** in `extensionsRequired` ausschließlich Extensions aus dieser Allowlist führen: `EXT_meshopt_compression`, `KHR_mesh_quantization`, `KHR_texture_transform`, `KHR_materials_emissive_strength` — alle vom vorgeschriebenen Loader unterstützt [R2]
- **DARF NICHT [MUST NOT]** `KHR_draco_mesh_compression` oder `KHR_texture_basisu` verwenden; deren Decoder sind separate Dateien, die die Card nicht ausliefert (`ha/lovelace-3d-home-view` §L)
- **DARF NICHT [MUST NOT]** `KHR_lights_punctual`-Lichter enthalten — ein Licht in der Datei ist immer an, während die Ansicht Licht aus dem Entitätszustand erzeugt; die Position einer Lampe wird als Anker ausgedrückt (§E)
- **DARF NICHT [MUST NOT]** von Kameras, Animationen, Skins oder Morph-Targets abhängen; die Card ignoriert sie, und ein Modell, das sie braucht, um richtig auszusehen, ist nicht konform
- **MUSS [MUST]** ein Metadaten-Objekt auf Modellebene unter `asset.extras.ha_home` tragen, mindestens mit `schema_version` (Integer, `1` für diese Spec), `kind` (`dwelling` oder `garden`, §J), `conformance` (die Stufe aus §I, die der Erzeuger beansprucht) und `origin` (ein kurzer Text, der den festen Punkt aus §B benennt, zum Beispiel „äußere Nordwest-Ecke, Fertigfußboden des Erdgeschosses")
- **SOLLTE [SHOULD]** in `asset.extras.ha_home` die Kompasspeilung der `-Z`-Achse des Modells festhalten (`north_offset_deg`), damit sonnenabhängige Beleuchtung ausgerichtet werden kann

### B. Koordinatensystem

- **MUSS [MUST]** den Ursprung von `home` auf einen festen, dokumentierten Punkt der Wohnung legen — eine benannte Außenecke auf Fertigfußboden-Niveau des Stockwerks mit `level: 0` — und **MUSS [MUST]** diesen Punkt über jeden Neuexport hinweg beibehalten; ein später darunter ergänztes Stockwerk verschiebt ihn nicht
- **MUSS [MUST]** jedem Etagen-Node denselben horizontalen Ursprung wie `home` geben und einen vertikalen Versatz gleich dem Fertigfußboden-Niveau dieses Stockwerks, sodass eine Höhe über dem Boden auf jedem Stockwerk dieselbe Zahl ist und horizontale Koordinaten zwischen den Stockwerken übereinanderliegen
- **MUSS [MUST]** auf `home` und auf Etagen-Nodes ausschließlich Translation verwenden — keine Rotation, keine Skalierung
- **MUSS [MUST]** jedem `room`-Node die Identitäts-Transformation relativ zu seiner Etage geben, sodass eine Position relativ zu einem Raum dasselbe Tripel ist wie relativ zu seiner Etage
- **MUSS [MUST]** das lokale Bezugssystem — Ursprung und Achsen — jedes Rollen-Nodes über Neuexporte hinweg unverändert lassen, sofern sich das physische Element nicht selbst bewegt hat; Platzierungen in der Card werden relativ zu diesen Bezugssystemen gespeichert, und die Zusage stabiler Positionen der Card reicht genau so weit wie diese Regel
- **MUSS [MUST]** das lokale Bezugssystem eines `wall`-, `door`-, `window`-, `cover`- und `furn`-Nodes mit `+Y` nach oben ausrichten; das lokale `X` eines `wall`-Nodes verläuft entlang der Wand
- **DARF NICHT [MUST NOT]** auf irgendeinem Node ungleichmäßige oder negative Skalierung verwenden und **SOLLTE [SHOULD]** überall Skalierung `1` haben: Relativ zu einem Node gespeicherte Positionen sind nur dann in Metern, wenn keine Skalierung dazwischenliegt
- **SOLLTE [SHOULD]** die dominante Wandrichtung der Wohnung an den Achsen `X` und `Z` ausrichten, damit die Viertelumdrehungs-Ansichten der Card gerade entlang der Wände blicken

### C. Node-Hierarchie

Das Modell ist ein Baum aus **Rollen-Nodes**. Jeder Rollen-Node ist ein glTF-Node mit einem Namen (§D) und Metadaten (§E); Dekoration ohne Rolle darf überall unterhalb von `home` hängen.

```text
home
├── floor_<key>                 one per storey
│   ├── room_<key>              one per room
│   │   ├── slab_<key>          the room's floor surface
│   │   ├── ceiling_<key>       the room's ceiling
│   │   ├── furn_<key>          one per piece of furniture
│   │   ├── bed_<key>           a pot, planter, or bed
│   │   ├── plant_<key>         one plant or one uniform group
│   │   └── anchor_<key>        a marked point (lamp, socket, sensor position)
│   ├── wall_<key>              one per wall segment
│   │   ├── door_<key>          a door leaf, origin on its hinge axis
│   │   ├── window_<key>        a window, optionally with a movable sash
│   │   └── cover_<key>         a blind or shutter
│   ├── stair_<key>
│   └── roof_<key>
└── …
```

- **MUSS [MUST]** mindestens einen `floor`-Node als direktes Kind von `home` enthalten
- **MUSS [MUST]** jeden `room`-Node als direktes Kind genau eines `floor`-Nodes platzieren
- **MUSS [MUST]** jeden `wall`-Node als direktes Kind eines `floor`-Nodes platzieren, nicht eines Raums — eine Wand zwischen zwei Räumen gehört zu keinem von beiden
- **MUSS [MUST]** `door`-, `window`- und `cover`-Nodes unterhalb des `wall`-Nodes platzieren, in dem sie sitzen, damit sie mit ihm abgesenkt oder ausgeblendet werden
- **MUSS [MUST]** `slab`-, `ceiling`- und `furn`-Nodes unterhalb des `room` platzieren, zu dem sie gehören
- **KANN [MAY]** `anchor`-Nodes unterhalb jedes Rollen-Nodes platzieren; ein Anker unterhalb eines beweglichen Nodes bewegt sich mit ihm
- **KANN [MAY]** `bed`-Nodes unterhalb eines `room` platzieren und `plant`-Nodes unterhalb eines `room` oder unterhalb des `bed`, in dem sie wachsen
- **DARF NICHT [MUST NOT]** einen `floor` unter einem anderen `floor` oder einen `room` unter einem anderen `room` verschachteln

### D. Benennung

- **MUSS [MUST]** jeden Rollen-Node `<role>_<key>` nennen, wobei `<role>` eines der Präfixe aus §C ist und `<key>` das Element identifiziert
- **MUSS [MUST]** jeden Node- und Mesh-Namen, ob Rollen-Node oder nicht, auf `^[a-z][a-z0-9_]*$` beschränken. Der vorgeschriebene Loader schreibt Namen um, bevor die Card sie sieht: Er ersetzt Whitespace durch Unterstriche und entfernt die Zeichen `[ ] . : /` [R3] — ein Name außerhalb des Musters ist nicht der Name, den die Card finden wird
- **MUSS [MUST]** jeden Namen über **alle Nodes, Meshes, Kameras und Szenen** des Assets hinweg eindeutig machen. glTF garantiert keine eindeutigen Namen [R1], und der Loader bedient all diese aus einem gemeinsamen Namens-Pool und hängt an einen wiederholten Namen `_1`, `_2`, … an [R2] — ein Duplikat wird stillschweigend zu einem anderen Namen. Beobachtet mit three.js 0.188.0 [R6]: Eine Szene namens `home` machte aus dem Wurzel-Node `home` ein `home_1`, ein zweiter Node gleichen Namens erhielt `_1`, und ein Mesh mit zwei Primitives lud als `<name>` und `<name>_1`. Die Szene **DARF NICHT [MUST NOT]** daher den Namen des Wurzel-Nodes tragen
- **MUSS [MUST]** daher einem Mesh einen Namen geben, der sich vom Node unterscheidet, der es verwendet (die Konvention: der Node-Name mit dem Suffix `_mesh`)
- **MUSS [MUST]** Namen als dauerhaft behandeln: Ein einmal veröffentlichter Name wird nie für ein anderes Element wiederverwendet und ändert sich bei einem Neuexport nie; Platzierungen in der Card-Konfiguration verweisen auf ihn
- **DARF NICHT [MUST NOT]** werkzeuggenerierte Standardnamen (`Cube.001`, `Object_12`) auf Rollen-Nodes ausliefern
- **SOLLTE NICHT [SHOULD NOT]** einen Schlüssel auf einen Unterstrich gefolgt von Ziffern enden lassen (`wall_3` ist als ganzer Name nur dann unbedenklich, wenn kein `wall` existiert, an das der Loader ein Suffix hängen könnte); die eigenen Suffixe des Loaders haben diese Form [R2]
- **SOLLTE [SHOULD]** Schlüssel wählen, die sagen, was das Element ist (`room_kitchen`, `door_balcony`, `wall_kitchen_north`), statt zu nummerieren

### E. Node-Metadaten

Jeder Rollen-Node trägt ein Objekt unter `extras.ha`. glTF reserviert `extras` für anwendungsspezifische Daten [R1], und der vorgeschriebene Loader reicht es unverändert als User-Data des Objekts an die Card weiter [R2].

- **MUSS [MUST]** auf jedem Rollen-Node `extras.ha.role` auf die Rolle setzen, die sein Namenspräfix angibt; wo beide sich widersprechen, ist das Modell nicht konform
- **MUSS [MUST]** auf einem `floor`-Node setzen: `level` (Integer, `0` für das Erdgeschoss, negativ unter der Erde) und `height` (Meter vom Fertigfußboden bis zur Oberkante der Wände)
- **KANN [MAY]** auf einem `floor`-Node setzen: `floor_id`, die Kennung der Home-Assistant-Etage, die er darstellt
- **KANN [MAY]** auf einem `room`-Node setzen: `area_id`, die Kennung des Home-Assistant-Bereichs, den er darstellt; **SOLLTE [SHOULD]** `label` setzen, einen menschenlesbaren Namen, der verwendet wird, wenn kein Bereich gebunden ist
- **MUSS [MUST]** auf einem `wall`-Node setzen: `exterior` (Boolean)
- **MUSS [MUST]** auf einem `door`-, einem beweglichen `window`- und einem `cover`-Node ein `motion`-Objekt setzen, das der Card ohne weitere Konfiguration mitteilt, wie sich das Element bewegt:
  - `type`: `hinge` (Rotation um eine lokale Achse), `slide` (Translation entlang einer lokalen Achse) oder `roll` (ein Behang, der sich entlang einer lokalen Achse ausfährt)
  - `axis`: `x`, `y` oder `z` im lokalen System des Nodes
  - `range`: der Wert am fernen Ende der Bewegung — Grad für `hinge`, Meter für `slide` und `roll`. Das Vorzeichen ist bedeutsam: Eine positive `hinge`-Range dreht gegen den Uhrzeigersinn, vom positiven Ende der Achse aus gesehen (Rechte-Hand-Regel), eine positive `slide`- oder `roll`-Range bewegt zum positiven Ende der Achse hin
  - `rest`: welches Ende die modellierte Pose ist — `closed` oder `open`. Default `closed` für Türen und Fenster, `open` für Behänge
- **MUSS [MUST]** `motion` so lesen: Die modellierte Pose ist das `rest`-Ende, und das Anwenden der vollen `range` erreicht das andere Ende — außer bei einem `cover`, dessen Geometrie immer seine volle Ausdehnung ist (§F): dort benennt `rest` das Ende, das die Karte zeigt, wenn kein Zustand bekannt ist, und `range` ist der vorzeichenbehaftete Weg vom eingefahrenen Ursprung zum voll ausgefahrenen Ende. Eine Tür (`rest: closed`, `hinge`, `y`, `90`) schwingt um 90 Grad auf; ein Rollo (`rest: open`, `roll`, `y`, `-1.4`) fährt 1,4 Meter nach unten aus, bis es geschlossen ist
- **MUSS [MUST]** eine zweiflügelige Tür oder ein Fenster mit zwei Flügeln als zwei Nodes modellieren, jeder mit eigener `motion`; ein Kippfenster ist ein `hinge` um eine horizontale Achse
- **KANN [MAY]** auf einem `door`-, `window`- oder `cover`-Node `entity_id` setzen und damit die Entität benennen, deren Zustand ihn bewegt
- **KANN [MAY]** auf einem `anchor`-Node setzen: `suggest`, die Entitäts-Domain, für die der Punkt gedacht ist (`light`, `sensor`, `switch`, `valve`, …), und `entity_id`
- **KANN [MAY]** auf einem `slab`-Node setzen: `surface`, eines von `floor`, `lawn`, `soil`, `mulch`, `paving`, `gravel`, `deck`, `water`; ohne Angabe ist die Oberfläche `floor`
- **MUSS [MUST]** auf einem `plant`-Node setzen: `form`, eines von `foliage`, `grass`, `shrub`, `tree`, `conifer`, `climber`, `succulent`, `palm`, `crop`; sowie `height` und `spread`, die modellierte Größe in Metern
- **KANN [MAY]** auf einem `plant`-Node setzen: `label`, `species` (Freitext) und `entity_id` — die Entität, die für die Pflanze steht, zum Beispiel der Pflege- oder Phasen-Sensor einer Pflanzenverwaltungs-Integration
- **MUSS [MUST]** auf einem `bed`-Node setzen: `bed_type`, eines von `pot`, `planter`, `raised_bed`, `ground_bed`, `tent`; **KANN [MAY]** `label` und `entity_id` setzen
- **DARF NICHT [MUST NOT]** unter `extras.ha` etwas ablegen, das hier nicht definiert ist; eigene Daten eines Erzeugers gehören unter einen anderen `extras`-Schlüssel. Ein Konsument **MUSS [MUST]** einen Schlüssel unter `extras.ha` ignorieren, den er nicht kennt, damit spätere Ergänzungen dieser Spec ihn nicht brechen
- **MUSS [MUST]** `extras.ha`-Werte auf JSON-Strings, Zahlen, Booleans und flache Objekte daraus beschränken

Home Assistant generiert Bereichs-Kennungen selbst [R4] und leitet eine Etagen-Kennung beim Anlegen aus dem Namen der Etage ab (quelltext-belegt: `_generate_id(name)` in der Floor-Registry [R8]), daher gelten `floor_id`, `area_id` und `entity_id` nur für eine Installation:

- **MUSS [MUST]** `floor_id`, `area_id` und `entity_id` in einem Modell weglassen, das zwischen Installationen geteilt werden soll
- **MUSS [MUST]** diese drei als **Defaults** behandeln: Die Card-Konfiguration überschreibt sie, und eine fehlende oder unbekannte Kennung lässt den Node ungebunden, statt zu scheitern
- **MUSS [MUST]** überall, wo ein Modell mit Kennungen erzeugt oder dokumentiert wird, angeben, dass die Datei dann offenlegt, welche Entitäten existieren und wo sie sind — und dass eine Datei unter dem `/local/`-Pfad von Home Assistant ohne Authentifizierung ausgeliefert wird (`ha/lovelace-3d-home-view` §K)

Ein illustrativer Auszug des JSON-Chunks (kein normatives Schema):

```json
{
  "asset": {
    "version": "2.0",
    "extras": { "ha_home": { "schema_version": 1, "kind": "dwelling", "conformance": "bound", "origin": "outer north-west corner, finished floor of the ground floor", "north_offset_deg": 12 } }
  },
  "nodes": [
    { "name": "floor_ground", "extras": { "ha": { "role": "floor", "level": 0, "height": 2.5, "floor_id": "ground_floor" } } },
    { "name": "room_kitchen", "extras": { "ha": { "role": "room", "label": "Kitchen", "area_id": "kitchen" } } },
    { "name": "wall_kitchen_north", "extras": { "ha": { "role": "wall", "exterior": true } } },
    { "name": "door_balcony", "extras": { "ha": { "role": "door", "entity_id": "binary_sensor.balcony_door", "motion": { "type": "hinge", "axis": "y", "range": 90, "rest": "closed" } } } },
    { "name": "anchor_kitchen_ceiling", "extras": { "ha": { "role": "anchor", "suggest": "light", "entity_id": "light.kitchen_ceiling" } } }
  ]
}
```

### F. Geometrie für die Puppenhaus-Darstellung

- **MUSS [MUST]** jedes Wand-**Segment** als eigenen `wall`-Node modellieren, geteilt an jeder Ecke und an jedem Anschluss einer anderen Wand — der Schnitt blendet ganze Nodes aus oder senkt sie ab, und eine Wand, die als ein Node um eine Ecke läuft, lässt sich nicht nur auf einer Seite schneiden
- **MUSS [MUST]** Wände als geschlossene Körper mit ihrer realen Dicke und mit ausgeschnittenen Tür- und Fensteröffnungen modellieren; eine abgesenkte Wand zeigt ihre Oberseite
- **MUSS [MUST]** den Ursprung eines `wall`-Nodes an den Fuß der Wand legen, auf Fertigfußboden-Niveau und an ein Ende des Segments; die Card senkt eine Wand ab, indem sie sie auf einer Höhe über diesem Fuß abschneidet, nie durch Skalierung
- **MUSS [MUST]** jedem Raum genau einen `slab`-Node geben, der die Bodenfläche des Raums abdeckt und nichts sonst — er ist die Fläche, die die Card für eine Zone tönt, und die Fläche, über die Platzierungen gezogen werden
- **MUSS [MUST]** `ceiling`- und `roof`-Geometrie in eigenen Nodes halten, nie mit Wänden oder Bodenflächen verschmolzen, damit sie ausgeblendet werden können
- **MUSS [MUST]** den Ursprung eines `door`-Nodes und eines Fensters mit Scharnier auf dessen Scharnierachse legen, und es in der Pose modellieren, die sein `motion.rest` benennt; die Bewegung über die volle `range` verläuft nur durch freien Raum
- **MUSS [MUST]** ein `cover` in voller Ausfahrlänge modellieren, mit dem Node-Ursprung am eingefahrenen Ende, damit die Card jede Zwischenstellung zeigen kann, indem sie es entlang der `motion`-Achse abschneidet; ein `window`-Node ist nur der bewegliche Flügel — der feste Rahmen gehört zur Wand
- **MUSS [MUST]** jedes Möbelstück in einem `furn`-Node halten, auf der Bodenfläche stehend, nicht mit dem Raum oder anderen Stücken verschmolzen
- **MUSS [MUST]** den Ursprung eines `plant`-Nodes dorthin legen, wo die Pflanze auf die Erde trifft, mit `+Y` nach oben, und eine Pflanze — oder eine einheitliche Gruppe wie eine Reihe derselben Kultur — in einem Node halten. Eine Hecke ist ein `wall` und ein Rasen ein `slab`, keine Pflanzen
- **MUSS [MUST]** den Ursprung eines `bed`-Nodes in die Mitte seiner Grundfläche legen; darin wachsende Pflanzen sind seine Kinder, sodass sie sich mit ihm bewegen
- **SOLLTE [SHOULD]** Pflanzen gleicher Form und Größe dasselbe glTF-Mesh nutzen lassen und eine einzelne Pflanze bei höchstens 300 Dreiecken halten — vorläufig, wie das Budget in §H
- **MUSS [MUST]** einen `stair`-Node unterhalb der unteren der beiden Etagen platzieren, die er verbindet, mit dem Ursprung am Fuß der Treppe, und die Treppenöffnung aus der Bodenfläche des oberen Raums ausschneiden
- **KANN [MAY]** ein `ceiling` oder `roof` neigen; `floor.height` ist dann die Oberkante der höchsten Wand dieses Stockwerks
- **MUSS [MUST]** einem `anchor`-Node keine Geometrie geben; er ist ein Punkt mit einer Orientierung
- **DARF NICHT [MUST NOT]** das Licht von Lampen in Texturen oder Vertex-Farben einbacken — die Ansicht beleuchtet die Szene aus dem Entitätszustand, und eingebackenes Lampenlicht geht nie aus; Ambient Occlusion **KANN [MAY]** eingebacken werden
- **SOLLTE [SHOULD]** die Meshes innerhalb eines Rollen-Nodes zusammenfassen, die ein Material teilen; die Node-Grenze ist, was die Card braucht, weitere Unterteilung kostet nur Draw-Calls

### G. Materialien und Texturen

- **MUSS [MUST]** das Metallic-Roughness-Materialmodell von glTF verwenden, optional mit den Extensions der Allowlist aus §A
- **MUSS [MUST]** Texturen als PNG oder JPEG einbetten [R1]
- **SOLLTE [SHOULD]** Texturen auf der längeren Seite bei höchstens 1024 Pixeln halten — vorläufig, abgeleitet aus dem Budget in §H: Eine RGBA-Textur mit 1024 Pixeln belegt dekodiert etwa 4 MB, mit Mipmaps etwa 5,3 MB, das Budget fasst also rund ein Dutzend davon; eine Textur mit 2048 Pixeln kostet das Vierfache
- **KANN [MAY]** Materialien zwischen beliebigen Nodes teilen; die Card tönt pro Node und klont ein geteiltes Material vorher (`ha/lovelace-3d-home-view` §F)
- **SOLLTE [SHOULD]** Wände und Bodenflächen einseitig rendern; geschlossene Körper brauchen keine Rückseiten
- **MUSS [MUST]** Alpha-Blending nur dort verwenden, wo es der Zweck ist (Fensterglas), und nie auf Wänden, Bodenflächen oder Decken

### H. Größe

Diese Spec besitzt das Modell-Budget. Jede Zahl ist **vorläufig** — gewählt für ein Wand-Tablet der Mittelklasse, nicht gemessen, weil noch keine Card und kein Modell existieren (siehe Kontext) — und gemeinsam mit den Budgets der Card in `ha/lovelace-3d-home-view` §I zu ersetzen.

| Größe | Vorläufiges Budget |
| --- | --- |
| Dreiecke | 150 000 |
| Dekodierter Texturspeicher | 64 MB |
| Draw-Calls (Mesh-Primitives) | 300 |
| Materialien | 50 |
| Nodes | 2 000 |
| Dateigröße | 25 MB |

- **MUSS [MUST]** innerhalb dieses Budgets bleiben; wo eine Card mehrere Dateien zusammen lädt — eine Wohnung und ihren Garten —, gilt das Budget für deren Summe
- **SOLLTE [SHOULD]** für die Auslieferung Meshopt-Kompression (`EXT_meshopt_compression`) anwenden; eine unkomprimierte Datei ist gleichermaßen konform
- **MUSS [MUST]** die sechs Größen des Budgets in der Ausgabe oder Dokumentation des Erzeugers angeben, damit die Budgetprüfung kein Raten erfordert

### I. Konformitätsstufen und Validierung

Ein Modell beansprucht in `asset.extras.ha_home.conformance` eine von drei Stufen. Jede Stufe schließt die vorige ein.

| Stufe | Verlangt | Was der Nutzer im Card-Editor noch tut |
| --- | --- | --- |
| `loadable` | §A; aus §B die Regeln für `home`; aus §D Namensmuster und Eindeutigkeit | Jede Rolle in der Card-Konfiguration zuweisen; Türbewegung von Hand beschreiben |
| `structured` | zusätzlich §C, §E ohne Kennungen, §F, §G, §H | HA-Etagen und -Bereiche zuweisen; Entitäten platzieren |
| `bound` | zusätzlich `floor_id` auf jeder Etage und `area_id` auf jedem Raum | Entitäten platzieren — oder nichts, wo Anker `entity_id` tragen |

- **MUSS [MUST]** die höchste Stufe beanspruchen, die das Modell tatsächlich erfüllt, und keine höhere
- **MUSS [MUST]** auf jeder Stufe den Khronos-glTF-Validator [R5] ohne Fehler bestehen
- **MUSS [MUST]** von einem Programm ohne Rendern prüfbar sein für alles, was der JSON-Chunk aussagt: die Regeln aus §A, §C, §D, §E und die Struktur-Regeln aus §J sowie die Transformations-Regeln aus §B. Die Regeln, die die physische Wohnung oder die Meshes betreffen — der feste Punkt aus §B, stabile Bezugssysteme über Exporte hinweg, §F und §G — brauchen die Geometrie, einen früheren Export oder einen Menschen, und ein Prüfer **MUSS [MUST]** sie als ungeprüft melden statt als bestanden
- **SOLLTE [SHOULD]** vom erzeugenden Werkzeug geprüft werden, bevor es die Datei übergibt, und das Prüfergebnis mit der Datei gemeldet werden
- **MUSS [MUST]** `schema_version` erhöhen, wenn eine spätere Revision dieser Spec die Bedeutung eines bestehenden Namens, einer Rolle oder eines Metadaten-Schlüssels ändert; Ergänzungen, die alte Konsumenten ignorieren können, ändern sie nicht

### J. Gartenmodell

Ein Garten wird als **eigene Datei** ausgeliefert, getrennt von der Wohnung: Er wird für sich geladen, budgetiert und neu erzeugt, und ein Nutzer ohne Garten zahlt nichts dafür. Der Kontrakt aus §A–§I gilt für ihn unverändert, außer wo dieser Abschnitt etwas anderes sagt.

- **MUSS [MUST]** `kind: garden` in `asset.extras.ha_home` setzen und den Wurzel-Node `garden` nennen; eine Wohnungsdatei setzt `kind: dwelling` und nennt ihn `home`
- **DARF NICHT [MUST NOT]** die Geometrie der Wohnung enthalten; die Grundfläche der Wohnung bleibt im Boden des Gartens frei
- **MUSS [MUST]** den Ursprung an einen festen, dokumentierten Punkt des Grundstücks legen — eine benannte Ecke des Grundstücks auf Geländeniveau — und ihn über Neuexporte hinweg beibehalten
- **MUSS [MUST]** mindestens einen `floor`-Node mit `level: 0` enthalten, der für das Gelände steht; seine `height` ist die Höhe des höchsten Zauns, der höchsten Hecke oder Gartenmauer, sodass „Wände oben" sie vollständig zeigt
- **MUSS [MUST]** jeden Teil des Gartens, den der Nutzer unterscheidet — Rasen, Terrasse, Gemüsebeet-Fläche, Einfahrt, Teich —, als `room`-Node mit genau einem `slab` modellieren, der `surface` trägt; `area_id` bindet ihn an den Home-Assistant-Bereich, den er darstellt
- **KANN [MAY]** eine Zone anheben oder absenken, indem ihr `slab` vertikal verschoben wird; das Gelände innerhalb eines Slabs ist eben
- **MUSS [MUST]** Zäune, Hecken und Gartenmauern als `wall`-Nodes nach den Regeln aus §F modellieren, mit `exterior: true` an der Grundstücksgrenze, und Tore als `door`-Nodes mit `motion`
- **DARF NICHT [MUST NOT]** `ceiling`-Nodes enthalten; das Dach einer Pergola oder eines Carports ist ein `roof`-Node
- **MUSS [MUST]** einen Schuppen, ein Gewächshaus oder ein anderes Nebengebäude als `furn`-Node modellieren, wenn das Dashboard es nur von außen zeigt; eines, das betreten wird und eigene Räume hat, ist eine Datei der Art `dwelling`
- **SOLLTE [SHOULD]** Bewässerungsauslässe, Wasserhähne und Sensorpositionen als `anchor`-Nodes mit dem passenden `suggest` markieren
- **MUSS [MUST]**, wo der Garten zu einem Wohnungsmodell gehört, in `asset.extras.ha_home.dwelling` angeben, wo dieses Modell steht: `position` (der Ursprung des `home`-Nodes der Wohnung im Bezugssystem des Gartens, drei Zahlen in Metern) und `rotation_deg` (seine Drehung um `+Y`). Die Card nutzt das, um die beiden Dateien zusammen zu platzieren; die Card-Konfiguration überschreibt es
- **MUSS [MUST]** `north_offset_deg` so angeben, dass nach Anwendung von `dwelling` beide Dateien in der Nordrichtung übereinstimmen

## Akzeptanzkriterien

Diese Kriterien fassen mehrere Anforderungen zusammen; jede Anforderung oben bleibt für sich normativ.

- [ ] Die Datei ist ein in sich geschlossenes `.glb` mit einer Default-Szene, einem nach seiner Art benannten Wurzel-Node (`home` oder `garden`), Metern und `+Y` oben (§A)
- [ ] `extensionsRequired` enthält nur Extensions der Allowlist; Draco, Basis und Punctual-Lichter fehlen (§A)
- [ ] `asset.extras.ha_home` trägt `schema_version`, `kind`, `conformance` und `origin`; keine Kamera, Animation, kein Skin oder Morph-Target wird gebraucht (§A)
- [ ] Der Ursprung ist der dokumentierte feste Punkt am Fertigfußboden von Level 0, Etagen-Nodes teilen seinen horizontalen Ursprung und liegen auf ihrem Fertigfußboden-Niveau, Räume haben die Identitäts-Transformation, und kein struktureller Node ist rotiert oder skaliert (§B)
- [ ] Die Bezugssysteme der Rollen-Nodes sind gegenüber dem vorigen Export unverändert, wo immer sich das Element nicht bewegt hat (§B)
- [ ] Mindestens eine Etage existiert, und keine Etage und kein Raum ist in einem anderen verschachtelt (§C)
- [ ] Etagen sind Kinder des Wurzel-Nodes, Räume und Wände sind Kinder einer Etage, Öffnungen sind Kinder ihrer Wand, Bodenflächen, Decken, Möbel und Beete sind Kinder ihres Raums, Pflanzen ihres Raums oder Beets (§C)
- [ ] Jeder Rollen-Node heißt `<role>_<key>`, jeder Node- und Mesh-Name passt auf `^[a-z][a-z0-9_]*$`, und kein Rollen-Node trägt einen Werkzeug-Standardnamen (§D)
- [ ] Jeder Name ist über Nodes, Meshes, Kameras und Szenen hinweg eindeutig, und kein Mesh teilt den Namen seines Nodes (§D)
- [ ] Jeder Rollen-Node hat `extras.ha.role` passend zu seinem Präfix, und `extras.ha` enthält nur Schlüssel, die diese Spec definiert (§E)
- [ ] Etagen tragen `level` und `height`, Wände tragen `exterior`, und jede Tür, jedes bewegliche Fenster und jeder Behang trägt ein `motion`-Objekt mit Typ, Achse, vorzeichenbehafteter Range und Ruhe-Ende (§E)
- [ ] Das Anwenden jeder `motion` über ihre volle Range bewegt das Element in der beabsichtigten Weise durch freien Raum (§E, §F)
- [ ] Ein geteiltes Modell trägt weder `floor_id` noch `area_id` noch `entity_id`; wo vorhanden, wirken sie als überschreibbare Defaults, und der Privatsphäre-Hinweis ist gegeben (§E)
- [ ] Wände sind geschlossene Körper mit ausgeschnittenen Öffnungen, pro Segment geteilt, mit dem Ursprung am Fuß (§F)
- [ ] Jeder Raum hat genau eine Bodenfläche; Decken und Dächer sind eigene Nodes (§F)
- [ ] Türen und Fenster mit Scharnier haben ihren Ursprung auf der Scharnierachse und sind in ihrer Ruhepose modelliert; Behänge sind voll ausgefahren modelliert, mit dem Ursprung am eingefahrenen Ende (§F)
- [ ] Jedes Möbelstück ist ein Node; Anker haben keine Geometrie; kein Lampenlicht ist eingebacken (§F)
- [ ] Jede Pflanze trägt `form`, `height` und `spread` und hat ihren Ursprung dort, wo sie auf die Erde trifft; jedes Beet trägt `bed_type`; Treppen hängen unter der unteren Etage (§E, §F)
- [ ] Ein Garten ist eine eigene Datei der Art `garden` mit dem Wurzel-Node `garden`, Zonen als Räumen mit je einem Slab, Zäunen und Hecken als Wänden, Toren als Türen und ohne die Geometrie der Wohnung (§J)
- [ ] Ein Garten, der zu einer Wohnung gehört, gibt die Lage der Wohnung an, und beide Dateien stimmen in der Nordrichtung überein (§J)
- [ ] Texturen sind eingebettetes PNG oder JPEG, und Alpha-Blending kommt nur auf Glas vor (§G)
- [ ] Die sechs Budget-Größen sind angegeben und liegen im Budget aus §H (§H)
- [ ] Die beanspruchte Konformitätsstufe ist die höchste erfüllte (§I)
- [ ] Die Datei besteht den Khronos-glTF-Validator ohne Fehler, und Regeln, die ein Programm nicht prüfen kann, werden als ungeprüft gemeldet (§I)
- [ ] Quality-Scale-Marker: nicht Teil der HA-Quality-Scale

## Referenzen

- Quellen abgerufen am 2026-12-25.
- [R1] Khronos Group — glTF 2.0 Specification (Koordinatensystem und Einheiten, Namen, `extras`, Bilder, Binär-Container) (P): <https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html>
- [R2] three.js — `examples/jsm/loaders/GLTFLoader.js` (unterstützte Extensions, `createUniqueName`, `assignExtrasToUserData`) (P): <https://github.com/mrdoob/three.js/blob/dev/examples/jsm/loaders/GLTFLoader.js>
- [R3] three.js — `src/animation/PropertyBinding.js` (`sanitizeNodeName`) (P): <https://github.com/mrdoob/three.js/blob/dev/src/animation/PropertyBinding.js>
- [R4] Home Assistant Developer Docs — Area registry (`docs/area_registry_index.md`) (P): <https://developers.home-assistant.io/docs/area_registry_index/>
- [R5] Khronos Group — glTF Validator (P): <https://github.com/KhronosGroup/glTF-Validator>
- [R6] Versuchslauf für diese Spec, 2026-12-25, Node 22, three.js 0.188.0 — nicht im Repository abgelegt: `GLTFLoader.parse` eines handgebauten Assets mit sperrigen und wiederholten Namen; `extras` landeten in `userData`, `asset.extras` im `asset` des Ergebnisses, der originale Node-Name in `userData.name`, und die Translation eines Etagen-Nodes blieb unverändert
- [R7] Blender Manual 4.4 — glTF-2.0-Add-on, Export-Option „Y Up: Export using glTF convention, +Y up"; Gegenprüfung zur Hochachse in [R1] (P): <https://docs.blender.org/manual/en/4.4/addons/import_export/scene_gltf2.html>
- [R8] Home Assistant core — `homeassistant/helpers/floor_registry.py` (`floor_id` aus `_generate_id(name)`; `level: int | None`) (P): <https://github.com/home-assistant/core/blob/dev/homeassistant/helpers/floor_registry.py>
- `ha/lovelace-3d-home-view`
- `ha/lovelace-3d-home-model-generation`
- `ha/upstream-docs-verification`

## Offene Fragen

- **Export-Rezepte**: Welche Modellierwerkzeuge `extras` schreiben, Node-Namen erhalten und Wände ohne manuelle Nacharbeit pro Segment teilen können, wurde nicht untersucht. Bis ein Pfad einmal durchgängig erprobt ist, ist der Kontrakt nicht gegen echte Werkzeug-Ausgabe getestet.
- **Generator**: Der Generator und sein Interview sind in `ha/lovelace-3d-home-model-generation` spezifiziert. Es existiert keine Implementierung, der Kontrakt ist also nicht gegen erzeugte Dateien getestet.
- **Prüfer**: §I verlangt mechanische Prüfbarkeit. Das Verhalten des Prüfers ist in `ha/lovelace-3d-home-model-generation` §E spezifiziert und in `scripts/home3d/check.py` umgesetzt. Er entscheidet die Regeln, die aus dem JSON-Chunk folgen, und berichtet die geometrischen — Wandkörper, Ursprünge, freie Bewegung — als ungeprüft.
- **Geländerelief**: §J modelliert einen Garten als ebene Zonen mit gestuften Höhen. Hänge und frei geformtes Gelände haben keine Rolle; kein reales Hanggrundstück wurde modelliert.
- **`KHR_meshopt_compression`**: Die Dokumentation des three.js-Loaders führt eine Extension `KHR_meshopt_compression` neben `EXT_meshopt_compression` auf (gesehen am 2026-12-25). §A erlaubt nur die `EXT`-Form; ob die `KHR`-Form ebenfalls erlaubt werden sollte, wurde nicht untersucht.
- **Budget-Zahlen**: Jede Zahl in §H und die Texturgröße in §G ist vorläufig. Sie bleiben offen, bis eine Card-Implementierung und ein reales Modell auf einem benannten Referenzgerät gemessen sind.
- **Split-Level**: §F platziert Treppen und erlaubt geneigte Decken, aber Wohnungen mit Halbgeschossen oder Galerien passen nicht sauber zu „ein Fertigfußboden-Niveau pro Etagen-Node"; kein realer Fall wurde modelliert.
- **Mehr-Datei-Modelle**: Eine Datei für die ganze Wohnung hält den Kontrakt einfach. Sehr große Häuser könnten eine Datei pro Stockwerk brauchen; das würde §A ändern und ist zurückgestellt, bis ein Modell das Budget überschreitet.
- **Erscheinung von Pflanzen über die Zeit**: Ein Pflanzen-Node hat eine modellierte Größe. Wachstumsphasen und Jahreszeiten — die eine Pflanzenverwaltungs-Integration wie Kamerplanter meldet — könnten Größe oder Aussehen treiben; wie, ist nicht spezifiziert, und `ha/lovelace-3d-home-view` hat keine Bindung dafür.
- **Instancing**: Identische Pflanzen teilen ein Mesh, bleiben aber getrennte Draw-Calls. Die Loader-Dokumentation führt `EXT_mesh_gpu_instancing` auf; ob es erlaubt werden soll, wurde nicht untersucht.
