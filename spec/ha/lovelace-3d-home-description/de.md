# HA-Dashboard: 3D-Wohnungsbeschreibung (Quellformat für die Modellerzeugung)

Status: draft

## Kontext

`ha/lovelace-3d-home-model-generation` beschreibt einen Skill, der einen Nutzer zu seiner Wohnung und seinem Garten befragt, und einen Generator, der die `.glb`-Dateien aus `ha/lovelace-3d-home-model` schreibt. Zwischen beiden liegt ein Dokument: die **Beschreibung**. Das Interview schreibt sie, der Nutzer kann sie lesen und korrigieren, und der Generator liest nichts anderes. Was der Generator wissen muss, muss also darin stehen, und was darin steht, muss genau eines bedeuten.

Diese Spec definiert dieses Dokument: seine Dateiform, seine Koordinaten-Konventionen, jedes Element und jeden Schlüssel, die Werte, die bei fehlendem Schlüssel gelten, wie Annahmen und der Stand des Interviews festgehalten werden, die Regeln, die eine Beschreibung gültig machen, und wie jedes Element auf Nodes des Modells abgebildet wird. Sie ersetzt die kurze Formatskizze, die der erste Entwurf von `ha/lovelace-3d-home-model-generation` in seinem §B trug.

Herkunft der Inhalte: Das Zielvokabular — Rollen, Metadaten-Schlüssel, Pflanzenformen, Beet-Typen, Oberflächen, das Namensmuster — ist `ha/lovelace-3d-home-model`. Die Wahl von JSON als Dateiform folgt aus der Generator-Regel „nichts außer der Standardbibliothek seiner Laufzeit" (`ha/lovelace-3d-home-model-generation` §D): Auf der Maschine, auf der dieser Entwurf entstand, importiert Python 3.14 `json` und `tomllib` aus seiner Standardbibliothek, während das installierte YAML-Modul auf ein Verzeichnis für Drittpakete auflöst (beobachtet am 2026-12-25 mit `python3 -c "import yaml; print(yaml.__file__)"`). Alles andere — die Menge der Elemente, die Art, wie Öffnungen verortet werden, die Wandableitung, die Benennung abgeleiteter Wände, die Standardmaße — ist eine **Design-Entscheidung dieser Spec**. Es wurde keine Beschreibung einer realen Wohnung in diesem Format geschrieben und kein Generator hat eine gelesen, das Format ist also unerprobt.

Abgrenzung: Wie das Interview fragt, gehört `ha/lovelace-3d-home-model-generation` §C, wie der Generator Geometrie baut, dessen §D. Wie die entstehende Datei aussieht, gehört `ha/lovelace-3d-home-model`. Diese Spec besitzt das Dokument dazwischen und sonst nichts.

Leser: der Autor des Interview-Skills, der Autor des Generators und seines Schemas sowie Nutzer, die eine Beschreibung von Hand bearbeiten.

Quality-Scale-Marker: Das Beschreibungsformat ist **nicht Teil der HA-Quality-Scale**.

## Ziele

- Ein Dokument, das alles enthält, was der Generator braucht — keine zweite Eingabe, kein Wert aus dem Gespräch
- Eine Form, die ein Nutzer ohne Werkzeug lesen und korrigieren kann: einfache Schlüssel, Meter, die Maße, die ein Maßband liefert
- Genau eine Bedeutung pro Dokument: Dieselbe Beschreibung ergibt immer dasselbe Modell
- Stabile Identität: Ein Element behält seinen Schlüssel und damit seinen Node-Namen über jede Neuerzeugung hinweg
- Ehrliche Zahlen: Jeder Wert, der nicht gemessen wurde, ist als solcher markiert
- Fortsetzbare Erfassung: Das Dokument selbst zeigt, wie weit das Interview kam

## Nicht-Ziele

- Das Interview und der Generator — `ha/lovelace-3d-home-model-generation`
- Der Aufbau des erzeugten `.glb` — `ha/lovelace-3d-home-model`
- Ein allgemeines Gebäude- oder CAD-Austauschformat; kein Import aus oder Export nach IFC, DXF oder Ähnlichem
- Gekrümmte Wände, geneigte Decken und Dächer, Geländerelief und Split-Level — in dieser Version nicht ausdrückbar
- Erscheinung jenseits einer Oberflächenart: Farben, Texturen und Möbelstile sind Sache des Generators
- Card-Konfiguration: Platzierungen, Ansichten und Ebenen bleiben in `ha/lovelace-3d-home-view`

## Anforderungen

### A. Dokument

- **MUSS [MUST]** ein JSON-Dokument pro Modellart sein, UTF-8 ohne Byte-Order-Mark, benannt `<name>.dwelling.json` oder `<name>.garden.json`; eine Wohnung und ihr Garten sind zwei Dokumente
- **MUSS [MUST]** ein JSON-Objekt sein, dessen Schlüssel genau die von dieser Spec definierten sind; ein Verbraucher lehnt einen unbekannten Schlüssel ab, statt ihn zu ignorieren, sodass ein Tippfehler nie stillschweigend einen Wert verliert
- **MUSS [MUST]** `schema_version` tragen (Integer, `1` für diese Spec); ein Verbraucher lehnt eine Version ab, die er nicht kennt
- **MUSS [MUST]** englische Schlüssel und Aufzählungswerte verwenden; `name`, `label`, `species`, `origin` und `note` sind Freitext in der Sprache des Nutzers
- **MUSS [MUST]** in sich geschlossen sein: keine Verweise auf andere Dateien, keine Includes, keine Werte, die erst bei der Erzeugung geliefert werden
- **MUSS [MUST]** als JSON Schema ausdrückbar sein, und jede Regel dieser Spec, die ein Schema nicht ausdrücken kann (Geometrie, Verweise zwischen Elementen), ist in §K aufgeführt
- **KANN [MAY]** `note` (String) am Dokument und an jedem Element tragen; Verbraucher ignorieren es. Es tritt an die Stelle von Kommentaren, die JSON nicht hat

### B. Einheiten, Bezugssystem und Schlüssel

- **MUSS [MUST]** jede Länge in Metern und jeden Winkel in Grad angeben, als JSON-Zahlen mit höchstens drei Nachkommastellen — ein Millimeter ist die Auflösung des Formats, und alle Vergleiche in dieser Spec sind bei dieser Auflösung exakt
- **MUSS [MUST]** das Koordinatensystem aus `ha/lovelace-3d-home-model` §B verwenden: `+Y` oben, der Ursprung am in `origin` benannten festen Punkt, am Fertigfußboden der Etage mit `level: 0`; `north_offset_deg` ist die Kompasspeilung der `-Z`-Achse
- **MUSS [MUST]** eine Grundriss-Position als `[x, z]` im Bezugssystem des Dokuments schreiben und eine räumliche Position als `[x, y, z]`; welche davon ein Schlüssel nimmt und relativ wozu, ist je Element angegeben
- **MUSS [MUST]** jedes Element über `key` identifizieren, passend zu `^[a-z][a-z0-9_]*$`, eindeutig innerhalb seiner Sammlung, nicht auf `_mesh` endend und nicht auf `_` gefolgt von Ziffern endend — der Schlüssel wird Teil eines Node-Namens, und diese Endungen kollidieren mit Namen, die der Loader oder der Generator erzeugt (`ha/lovelace-3d-home-model` §D)
- **DARF NICHT [MUST NOT]** einen Schlüssel ändern oder wiederverwenden, sobald ein aus dem Dokument erzeugtes Modell übergeben wurde; ein entferntes Element nimmt seinen Schlüssel mit
- **MUSS [MUST]** auf ein anderes Element über dessen Schlüssel verweisen; ein Verweis auf einen nicht existierenden Schlüssel macht das Dokument ungültig

### C. Oberste Ebene

| Schlüssel | Typ | Pflicht | Bedeutung |
| --- | --- | --- | --- |
| `schema_version` | Integer | ja | `1` |
| `kind` | `dwelling` \| `garden` | ja | Welches Modell das Dokument beschreibt |
| `name` | String | ja | Anzeigename |
| `origin` | String | ja | Der feste Bezugspunkt in Worten |
| `north_offset_deg` | Zahl | nein | Kompasspeilung von `-Z`; fehlend heißt unbekannt |
| `defaults` | Objekt | nein | Überschreibungen der Standardmaße (§J) |
| `floors` | Array | ja | Mindestens eine (§D) |
| `rooms` | Array | ja | Räume einer Wohnung, Zonen eines Gartens (§D) |
| `walls` | Array | nein | Explizite Wände, Zäune, Hecken (§E) |
| `openings` | Array | nein | Türen, Fenster, Tore, Durchgänge (§F) |
| `stairs` | Array | nein | §G |
| `furniture` | Array | nein | §G |
| `beds` | Array | nein | §H |
| `plants` | Array | nein | §H |
| `anchors` | Array | nein | §H |
| `dwelling` | Objekt | nur Garten, optional | Wo die Wohnung auf dem Grundstück steht (§I) |
| `assumed` | Objekt | ja, darf leer sein | Werte, die nicht gemessen wurden (§J) |
| `progress` | Objekt | nein | Stand des Interviews (§J) |
| `note` | String | nein | Freitext |

### D. Etagen und Räume

**Etage** (floor)

| Schlüssel | Typ | Pflicht | Bedeutung |
| --- | --- | --- | --- |
| `key`, `name` | String | ja | Identität und Anzeigename |
| `level` | Integer | ja | Reihenfolge der Stockwerke; genau eine Etage einer Wohnung hat `0`; das Gelände eines Gartens hat `0` |
| `elevation` | Zahl | ja | Fertigfußboden über dem Ursprung; `0` für Level `0` |
| `height` | Zahl | nein | Lichte Höhe des Stockwerks; Default aus §J |
| `floor_id` | String | nein | Home-Assistant-Etagen-Kennung (§J) |

**Raum** (room) — ein Raum einer Wohnung oder eine Zone eines Gartens

| Schlüssel | Typ | Pflicht | Bedeutung |
| --- | --- | --- | --- |
| `key`, `name` | String | ja | Identität und Anzeigename |
| `floor` | Etagen-Schlüssel | ja | Die Etage, auf der er liegt |
| `outline` | Array von `[x, z]` | ja | Eckpunkte in Reihenfolge, mindestens drei |
| `height` | Zahl | nein | Lichte Höhe dieses Raums, wo sie von der der Etage abweicht |
| `surface` | Oberflächenart | nein | Einer der `surface`-Werte aus `ha/lovelace-3d-home-model` §E; Default `floor` in einer Wohnung; Pflicht in einem Garten |
| `ceiling` | Boolean | nein | Ob eine Decke erzeugt wird; Default `true` in einer Wohnung; in einem Garten nicht erlaubt |
| `elevation` | Zahl | nein | Vertikaler Versatz der Oberfläche gegenüber ihrer Etage; Default `0` |
| `area_id` | String | nein | Home-Assistant-Bereichs-Kennung (§J) |

- **MUSS [MUST]** `outline` als die **Innenflächen** des Raums nehmen: die lichten Maße zwischen fertigen Wänden. Die Punkte dürfen in beliebiger Richtung laufen; der letzte Punkt wird mit dem ersten verbunden; Kante `n` läuft von Punkt `n` zu Punkt `n + 1`, gezählt ab `0`
- **MUSS [MUST]** einen Umriss frei von Selbstkreuzungen, wiederholten Punkten und drei aufeinanderfolgenden Punkten auf einer Linie halten
- **DARF NICHT [MUST NOT]** zwei Räume einer Etage überlappen lassen
- **MUSS [MUST]** in einem Garten Zonen dort, wo sie aneinandergrenzen, Kante an Kante ohne Lücke aufeinandertreffen lassen

### E. Wände

- **MUSS [MUST]** die Wände einer **Wohnung** aus den Raum-Umrissen ableiten, Kante für Kante: Wo eine Kante einer parallelen Kante eines anderen Raums derselben Etage in einem Abstand von höchstens `max_wall_thickness` gegenüberliegt, ist der Teil, in dem beide sich überdecken, eine **Innenwand**, die genau diesen Abstand füllt; jeder andere Teil einer Kante ist eine **Außenwand** der Stärke `exterior_wall`, die von der Kante nach außen steht
- **MUSS [MUST]** einer abgeleiteten Wand die Höhe des höchsten Raums geben, den sie begrenzt
- **MUSS [MUST]** eine abgeleitete Wand dort teilen, wo die Wand auf ihrer anderen Seite wechselt, und an jeder Ecke, und jedes entstehende Segment mit `<room>_e<edge><letter>` benennen — der Raum, der Kanten-Index und `a`, `b`, … entlang der Richtung der Kante. Eine Wand zwischen zwei Räumen gehört dem Raum, der in `rooms` zuerst kommt
- **DARF NICHT [MUST NOT]** in einem **Garten** Wände ableiten; jeder Zaun, jede Hecke und jede Gartenmauer ist ein expliziter Eintrag

**Wand** (wall) — eine explizite Wand

| Schlüssel | Typ | Pflicht | Bedeutung |
| --- | --- | --- | --- |
| `key` | String | ja | Darf nicht die Form eines abgeleiteten Wandschlüssels haben |
| `floor` | Etagen-Schlüssel | ja | Die Etage, auf der sie steht |
| `from`, `to` | `[x, z]` | ja | Enden ihrer Mittellinie |
| `thickness`, `height` | Zahl | nein | Defaults aus §J, nach `look` |
| `look` | `wall` \| `fence` \| `hedge` | nein | Default `wall` |
| `exterior` | Boolean | nein | Default `false` in einer Wohnung, `true` in einem Garten |
| `replaces` | abgeleiteter Wandschlüssel | nein | Die abgeleitete Wand, an deren Stelle dieser Eintrag tritt |

- **KANN [MAY]** in einer Wohnung eine explizite Wand für das verwenden, was die Umrisse nicht sagen können: eine frei stehende Trennwand, eine halbhohe Wand, eine Wand anderer Stärke. Mit `replaces` entfällt die abgeleitete Wand, und Öffnungen, die auf sie verwiesen, gehen auf die explizite Wand über
- **DARF NICHT [MUST NOT]** eine explizite Wand das Innere eines Raums kreuzen lassen, sofern das nicht als Trennwand im Raum gemeint ist; sie ändert nie den Umriss eines Raums

### F. Öffnungen

| Schlüssel | Typ | Pflicht | Bedeutung |
| --- | --- | --- | --- |
| `key` | String | ja | Identität |
| `type` | `door` \| `window` \| `gate` \| `passage` | ja | Ein Durchgang ist eine Öffnung ohne Flügel |
| `room`, `edge` | Raum-Schlüssel, Integer | eine der zwei Formen | Die Umrisskante, auf der die Öffnung liegt |
| `wall` | Wand-Schlüssel | eine der zwei Formen | Die explizite Wand, auf der die Öffnung liegt |
| `offset` | Zahl | ja | Abstand entlang der Kante oder Wand, von ihrem Anfang, bis zur **Mitte** der Öffnung |
| `width`, `height` | Zahl | nein | Defaults aus §J, nach `type`; ein Durchgang ohne `height` reicht bis zur Oberkante der Wand |
| `sill` | Zahl | nein | Unterkante über dem Fertigfußboden; Default `0`, für ein Fenster aus §J |
| `operation` | `hinged` \| `sliding` \| `fixed` | nein | Default `hinged` für Tür und Tor, `fixed` für ein Fenster; an einem Durchgang nicht erlaubt |
| `opens_into` | Raum-Schlüssel \| `outside` | nein | Die Seite, zu der der Flügel schwingt oder gleitet; Default: der in `room` genannte Raum |
| `hinge` | `left` \| `right` | nein | Die Bandseite, gesehen von der in `opens_into` genannten Seite mit Blick auf die Öffnung; Default `left` |
| `cover` | Objekt `{ side, entity_id }` | nein | Ein Rollo oder Rollladen; `side` ist `inside` oder `outside`, Default `outside` |
| `entity_id` | String | nein | Die Entität, die die Öffnung meldet oder antreibt (§J) |

- **MUSS [MUST]** eine Öffnung über genau eine der zwei Formen verorten — `room` mit `edge` oder `wall` —, nie über Koordinaten, sodass die Öffnung auf ihrer Wand bleibt, wenn ein Maß korrigiert wird
- **MUSS [MUST]** die Öffnung in ihre Kante oder Wand einpassen: `offset` minus und plus die halbe `width` liegen innerhalb ihrer Länge, `sill` plus `height` überschreitet die Höhe der Wand nicht, und keine zwei Öffnungen einer Wand überlappen
- **MUSS [MUST]**, wo eine Kante in mehrere abgeleitete Wände geteilt ist, die Öffnung in das Segment setzen, das ihre Mitte enthält; eine Öffnung, die zwei Segmente überspannt, macht das Dokument ungültig

### G. Treppen und Möbel

**Treppe** (stair)

| Schlüssel | Typ | Pflicht | Bedeutung |
| --- | --- | --- | --- |
| `key` | String | ja | Identität |
| `from`, `to` | Etagen-Schlüssel | ja | Untere und obere Etage |
| `at` | `[x, z]` | ja | Mitte ihrer Antrittskante |
| `size` | `[width, run]` | ja | Breite und horizontale Länge |
| `rotation_deg` | Zahl | nein | Richtung des Aufstiegs um `+Y`; `0` steigt in Richtung `-Z` |

- **MUSS [MUST]** einen geraden Lauf beschreiben; die Öffnung in der oberen Etage ist das Rechteck, das der Lauf überdeckt. Gewendelte Treppen und Wendeltreppen werden durch ihren umschließenden Lauf angenähert und unter `assumed` festgehalten

**Möbel** (furniture)

| Schlüssel | Typ | Pflicht | Bedeutung |
| --- | --- | --- | --- |
| `key` | String | ja | Identität |
| `room` | Raum-Schlüssel | ja | Der Raum, in dem es steht |
| `type` | Möbeltyp | ja | `sofa`, `table`, `chair`, `bedstead`, `wardrobe`, `shelf`, `counter`, `appliance`, `desk`, `bathtub`, `shower`, `toilet`, `basin`, `shed`, `box` |
| `at` | `[x, z]` | ja | Mitte seiner Grundfläche, im Bezugssystem des Dokuments |
| `size` | `[width, height, depth]` | ja | Außenmaße |
| `rotation_deg` | Zahl | nein | Um `+Y`; Default `0` |
| `label` | String | nein | Anzeigename |

- **MUSS [MUST]** `box` für alles verwenden, was dem Katalog fehlt; die Beschreibung nennt nie eine Form, die der Generator nicht hat

### H. Beete, Pflanzen und Anker

**Beet** (bed)

| Schlüssel | Typ | Pflicht | Bedeutung |
| --- | --- | --- | --- |
| `key` | String | ja | Identität |
| `room` | Raum-Schlüssel | ja | Der Raum oder die Zone, in der es steht |
| `bed_type` | Beet-Typ | ja | Einer der `bed_type`-Werte aus `ha/lovelace-3d-home-model` §E |
| `at` | `[x, z]` | ja | Mitte seiner Grundfläche |
| `size` | `[width, height, depth]` | ja | Außenmaße; `height` `0` für ein bodengleiches Beet |
| `base` | Zahl | nein | Höhe seiner Unterkante über der Oberfläche des Raums — eine Fensterbank, ein Regal; Default `0` |
| `rotation_deg` | Zahl | nein | Um `+Y`; Default `0` |
| `label`, `entity_id` | String | nein | Anzeigename; die Entität, die für das Beet steht (§J) |

**Pflanze** (plant)

| Schlüssel | Typ | Pflicht | Bedeutung |
| --- | --- | --- | --- |
| `key` | String | ja | Identität |
| `room` oder `bed` | Schlüssel | genau einer | Wo sie wächst |
| `form` | Pflanzenform | ja | Einer der `form`-Werte aus `ha/lovelace-3d-home-model` §E |
| `height`, `spread` | Zahl | ja | Größe einer Pflanze, wie sie gezeigt werden soll |
| `at` | `[x, z]` | ja | Mit `room`: im Bezugssystem des Dokuments. Mit `bed`: relativ zur Mitte des Beets, im gedrehten Bezugssystem des Beets |
| `count` | Integer | nein | Anzahl gleicher Pflanzen; Default `1` |
| `spacing` | Zahl | nein | Abstand zwischen Nachbarn; Default `spread` |
| `rotation_deg` | Zahl | nein | Richtung der Reihe; Default `0` |
| `label`, `species`, `entity_id` | String | nein | Anzeigename; Art als Freitext; die Entität, die für die Pflanze steht (§J) |

- **MUSS [MUST]** `count` größer als `1` als ein Element lesen: eine einzelne Reihe gleicher Pflanzen, zentriert auf `at`, entlang der um `rotation_deg` gedrehten lokalen `X`-Achse. Pflanzen, die in Home Assistant unterschieden werden, sind getrennte Elemente
- **MUSS [MUST]** eine Pflanze, die in einem Beet wächst, innerhalb der Grundfläche des Beets halten

**Anker** (anchor)

| Schlüssel | Typ | Pflicht | Bedeutung |
| --- | --- | --- | --- |
| `key` | String | ja | Identität |
| `parent` | Objekt `{ collection, key }` | ja | Das Element, zu dem er gehört — ein Raum, eine Wand, eine Öffnung, ein Möbel, ein Beet oder eine Pflanze |
| `at` | `[x, y, z]` | ja | Relativ zum Ursprung des Elternelements, wie `ha/lovelace-3d-home-model` §F ihn definiert; bei einem Raum im Bezugssystem des Dokuments mit `y` über der Oberfläche des Raums |
| `suggest` | String | nein | Die Entitäts-Domain, für die der Punkt gedacht ist |
| `entity_id` | String | nein | §J |

### I. Garten

- **MUSS [MUST]** in einem Dokument der Art `garden` das Grundstück als Zonen beschreiben: Jeder Teil, den der Nutzer unterscheidet, ist ein Raum mit `surface`; die Zonen zusammen sind das Grundstück
- **MUSS [MUST]** die Grundfläche der Wohnung von Zonen unbedeckt lassen, wo der Garten zu einer Wohnung gehört

**`dwelling`**

| Schlüssel | Typ | Pflicht | Bedeutung |
| --- | --- | --- | --- |
| `position` | `[x, y, z]` | ja | Der Ursprung der Wohnung im Bezugssystem des Gartens |
| `rotation_deg` | Zahl | ja | Die Drehung der Wohnung um `+Y` |
| `footprint` | Array von `[x, z]` | nein | Äußerer Umriss der Wohnung im Bezugssystem des Gartens |

- **MUSS [MUST]**, wo `footprint` angegeben ist, jede Zone außerhalb davon halten
- **MUSS [MUST]** `north_offset_deg` in beiden Dokumenten so angeben, dass sie nach Anwendung von `dwelling` übereinstimmen, oder in keinem

### J. Defaults, Annahmen, Bindungen, Fortschritt

**Standardmaße** — Schlüssel von `defaults`, mit dem Wert, der bei fehlendem Schlüssel gilt:

| Schlüssel | Wert | Gilt für |
| --- | --- | --- |
| `storey_height` | 2.50 | `floor.height` |
| `interior_wall` | 0.12 | Explizite Wände mit `look: wall` in einer Wohnung |
| `exterior_wall` | 0.30 | Abgeleitete Außenwände |
| `max_wall_thickness` | 0.60 | Die Wandableitung aus §E |
| `door_width`, `door_height` | 0.90, 2.00 | Türen und Durchgänge |
| `window_width`, `window_height`, `window_sill` | 1.20, 1.20, 0.90 | Fenster |
| `gate_width` | 1.00 | Tore; die Höhe eines Tors ist die seiner Wand |
| `fence_height`, `fence_thickness` | 1.20, 0.05 | Wände mit `look: fence` |
| `hedge_height`, `hedge_thickness` | 1.80, 0.60 | Wände mit `look: hedge` |
| `garden_wall_height`, `garden_wall_thickness` | 1.00, 0.24 | Wände mit `look: wall` in einem Garten |

- **MUSS [MUST]** diese als Design-Defaults dieser Spec behandeln — plausible Werte, keine Messungen und keine Baunormen
- **MUSS [MUST]** einen fehlenden Wert in dieser Reihenfolge auflösen: der eigene Schlüssel des Elements, dann `defaults`, dann die Tabelle

**`assumed`** — ein Objekt, dessen Schlüssel Pfade und dessen Werte `default` oder `estimate` sind:

- **MUSS [MUST]** einen Pfad als `<collection>.<key>.<field>` schreiben (`floors.ground.height`, `openings.living_south.width`) oder als `defaults.<field>` für einen überschriebenen Default, der selbst eine Schätzung ist
- **MUSS [MUST]** mit `default` jedes Maß aufführen, das das Interview §J überlassen hat, obwohl der Nutzer gefragt wurde, und mit `estimate` jeden Wert, den der Nutzer als ungefähr angegeben hat; ein Wert, der weder aufgeführt ist noch fehlt, gilt als gemessen
- **DARF NICHT [MUST NOT]** einen Pfad aufführen, der nicht auf einen Wert des Dokuments auflöst

**Bindungen** — `floor_id`, `area_id` und `entity_id`:

- **MUSS [MUST]** überall optional sein; ein Dokument ohne jede Kennung ist vollständig und ergibt ein Modell der Stufe `structured`
- **MUSS [MUST]** unverändert in `extras.ha` des Modells kopiert werden; das Format prüft sie nicht gegen eine Home-Assistant-Instanz
- **MUSS [MUST]** denselben Hinweis tragen wie das Modell: Ein Dokument mit Kennungen legt offen, welche Entitäten existieren und wo, und ist so privat zu halten wie das daraus erzeugte Modell

**`progress`** — vom Interview geschrieben, vom Generator ignoriert:

| Schlüssel | Typ | Bedeutung |
| --- | --- | --- |
| `language` | String | Sprach-Tag des Interviews |
| `steps` | Objekt: Schritt → `open` \| `confirmed` | Schritte aus `ha/lovelace-3d-home-model-generation` §C; ein fehlender Schritt wurde nicht erreicht |
| `plans_confirmed` | Array von Etagen-Schlüsseln | Etagen, deren Planzeichnung der Nutzer bestätigt hat |

- **MUSS [MUST]** diese Schrittnamen verwenden: für eine Wohnung `scope`, `reference`, `floors`, `rooms`, `heights`, `openings`, `stairs`, `furniture`, `plants`, `anchors`, `bindings`; für einen Garten `scope`, `plot`, `dwelling`, `zones`, `boundaries`, `plants`, `anchors`, `outbuildings`, `bindings`
- **MUSS [MUST]** eine Etage aus `plans_confirmed` entfernen, wenn sich ein Raum, eine Wand oder eine Öffnung dieser Etage ändert

### K. Gültigkeit und Abbildung auf das Modell

- **MUSS [MUST]** ein Dokument nur dann als gültig zählen, wenn es das Schema erfüllt und diese Regeln, die ein Schema nicht ausdrücken kann: Verweise lösen auf (§B); Schlüssel sind eindeutig und wohlgeformt (§B); Umrisse sind wohlgeformt und Räume überlappen nicht (§D); explizite Wandschlüssel sehen nicht abgeleitet aus und `replaces` nennt eine Wand, die die Umrisse ergeben (§E); Öffnungen passen und überlappen nicht (§F); Pflanzen liegen innerhalb ihres Beets (§H); Zonen bleiben außerhalb der Grundfläche (§I); `assumed`-Pfade lösen auf (§J)
- **MUSS [MUST]** jeden Verstoß mit der betroffenen Sammlung, dem Schlüssel und dem Feld melden lassen
- **MUSS [MUST]** Elemente wie folgt auf Nodes aus `ha/lovelace-3d-home-model` abbilden, sodass ein Schlüssel den Node-Namen festlegt:

| Element | Nodes |
| --- | --- |
| Etage `k` | `floor_k` |
| Raum `k` | `room_k`, `slab_k` und `ceiling_k`, wo eine Decke erzeugt wird |
| abgeleitete Wand von Raum `r`, Kante `n`, Segment `a` | `wall_r_ena` — zum Beispiel `wall_living_e1a` |
| explizite Wand `k` | `wall_k` |
| Öffnung `k` | `door_k` für eine Tür oder ein Tor, `window_k` für ein Fenster, kein Node für einen Durchgang; `cover_k` für ihren Behang |
| Treppe `k`, Möbel `k`, Beet `k`, Pflanze `k`, Anker `k` | `stair_k`, `furn_k`, `bed_k`, `plant_k`, `anchor_k` |

- **MUSS [MUST]** `kind`, `origin`, `north_offset_deg` und, in einem Garten, `dwelling.position` und `dwelling.rotation_deg` in `asset.extras.ha_home` des Modells schreiben; `name`, `note`, `assumed` und `progress` bleiben in der Beschreibung

Eine illustrative Beschreibung einer Wohnung (gekürzt):

```json
{
  "schema_version": 1,
  "kind": "dwelling",
  "name": "Apartment",
  "origin": "outer north-west corner, finished floor of the ground floor",
  "floors": [
    { "key": "ground", "name": "Ground floor", "level": 0, "elevation": 0 }
  ],
  "rooms": [
    { "key": "living", "floor": "ground", "name": "Living room",
      "outline": [[0.3, 0.3], [5.3, 0.3], [5.3, 4.3], [0.3, 4.3]] },
    { "key": "kitchen", "floor": "ground", "name": "Kitchen",
      "outline": [[5.42, 0.3], [8.4, 0.3], [8.4, 4.3], [5.42, 4.3]] }
  ],
  "openings": [
    { "key": "living_kitchen", "type": "door", "room": "living", "edge": 1, "offset": 1.7,
      "opens_into": "kitchen" },
    { "key": "living_south", "type": "window", "room": "living", "edge": 2, "offset": 2.2,
      "width": 1.6, "operation": "hinged", "cover": {} }
  ],
  "beds": [
    { "key": "windowsill", "room": "living", "bed_type": "planter", "at": [2.8, 4.1],
      "size": [1.2, 0.2, 0.25], "base": 0.9 }
  ],
  "plants": [
    { "key": "monstera", "room": "living", "form": "foliage", "height": 1.1, "spread": 0.8,
      "at": [0.8, 3.8] },
    { "key": "basil", "bed": "windowsill", "form": "crop", "height": 0.25, "spread": 0.2,
      "at": [0, 0], "count": 3, "spacing": 0.3 }
  ],
  "assumed": {
    "floors.ground.height": "default",
    "openings.living_kitchen.width": "default",
    "openings.living_kitchen.height": "default",
    "plants.monstera.height": "estimate"
  },
  "progress": {
    "language": "de",
    "steps": { "scope": "confirmed", "reference": "confirmed", "floors": "confirmed",
               "rooms": "confirmed", "heights": "confirmed", "openings": "open" },
    "plans_confirmed": []
  }
}
```

Gelesen mit den Regeln oben: Die beiden Räume liegen einander in 0,12 m gegenüber, also wird Kante 1 von `living` zur Innenwand `wall_living_e1a`, die `door_living_kitchen` trägt; die übrigen Kanten werden zu 0,30 m starken Außenwänden, wodurch die äußere Nordwest-Ecke im Ursprung liegt.

## Akzeptanzkriterien

Diese Kriterien fassen mehrere Anforderungen zusammen; jede Anforderung oben bleibt für sich normativ.

- [ ] Eine Beschreibung ist ein in sich geschlossenes JSON-Dokument pro Art mit `schema_version`, und ein Dokument mit unbekanntem Schlüssel oder unbekannter Version wird abgelehnt (§A)
- [ ] Alle Längen sind Meter mit höchstens drei Nachkommastellen, Positionen nutzen das Bezugssystem des Modells, und jeder Schlüssel passt zum Muster, ist in seiner Sammlung eindeutig und meidet die reservierten Endungen (§B)
- [ ] Die oberste Ebene und jedes Element verwenden genau die Schlüssel aus §C–§I mit ihren Typen und Pflichtangaben (§C–§I)
- [ ] Raum-Umrisse sind Innenflächen, wohlgeformt und überlappungsfrei (§D)
- [ ] Wohnungswände folgen aus den Umrissen mit deterministischen Schlüsseln; Gartenwände sind nur explizit; eine explizite Wand kann eine abgeleitete ersetzen (§E)
- [ ] Jede Öffnung ist über Kante oder Wand plus Abstand verortet, passt und überlappt keine andere (§F)
- [ ] Treppen sind gerade Läufe; Möbel verwenden einen Katalogtyp oder `box` (§G)
- [ ] Beete, Pflanzen und Anker tragen ihre Pflichtschlüssel; eine Pflanzenreihe ist ein Element; Pflanzen in einem Beet bleiben darin (§H)
- [ ] Ein Garten besteht aus Zonen mit Oberflächen, gibt die Lage der Wohnung an, wo er eine hat, und hält Zonen von der Grundfläche fern (§I)
- [ ] Fehlende Maße lösen über `defaults` und die Tabelle auf; jeder nicht gemessene Wert steht unter `assumed` als `default` oder `estimate` (§J)
- [ ] Ein Dokument ohne Kennungen ist vollständig; Kennungen gehen unverändert ins Modell (§J)
- [ ] `progress` hält die Schritte des Interviews und die bestätigten Pläne fest, und der Generator ignoriert es (§J)
- [ ] Gültigkeit umfasst das Schema und die aufgeführten Regeln darüber hinaus, und jeder Verstoß nennt Sammlung, Schlüssel und Feld (§K)
- [ ] Jedes Element wird auf die Node-Namen aus §K abgebildet, sodass eine Neuerzeugung die Namen erhält (§K)
- [ ] Quality-Scale-Marker: nicht Teil der HA-Quality-Scale

## Referenzen

- Quellen abgerufen am 2026-12-25.
- [R1] ECMA-404 — The JSON data interchange syntax (P): <https://ecma-international.org/publications-and-standards/standards/ecma-404/>
- [R2] JSON Schema — Draft 2020-12 (P): <https://json-schema.org/draft/2020-12>
- [R3] Beobachtung für diese Spec, 2026-12-25, Python 3.14.6 — nicht im Repository abgelegt: `import json, tomllib` gelingt aus der Standardbibliothek; `import yaml` löst auf ein Verzeichnis für Drittpakete auf
- `ha/lovelace-3d-home-model`
- `ha/lovelace-3d-home-model-generation`
- `ha/lovelace-3d-home-view`

## Offene Fragen

- **Unerprobtes Format**: Es wurde keine reale Wohnung beschrieben und kein Generator hat eine Beschreibung gelesen. L-förmige Räume und schräge Wände folgen aus den Regeln; ob die Wandableitung dort trägt, wo drei oder mehr Räume bei unterschiedlichen Wandstärken zusammentreffen, wurde nicht durchgearbeitet.
- **Stabilität abgeleiteter Wandschlüssel**: Eine abgeleitete Wand ist nach dem Kanten-Index eines Raums benannt. Das Einfügen einer Ecke in einen Umriss nummeriert die Kanten dahinter neu, benennt damit deren Wände um und bricht Card-Platzierungen, die auf sie verweisen. Ob Kanten eigene Schlüssel brauchen, wurde nicht entschieden.
- **JSON gegen Lesbarkeit**: JSON wurde gewählt, weil jede in Frage kommende Laufzeit es ohne Abhängigkeit liest. Es hat keine Kommentare und ist weniger angenehm zu bearbeiten als YAML. Sollte die Laufzeit des Generators feststehen und einen YAML- oder TOML-Leser mitbringen, kann die Wahl neu betrachtet werden; das Datenmodell bliebe.
- **Schema-Datei**: §A verlangt, dass das Format als JSON Schema ausdrückbar ist. `scripts/home3d/description.schema.json` deckt Schlüssel, Typen, Aufzählungen und Pflichtfelder ab; die geometrischen und referenziellen Regeln aus §C–§K prüft der Validator im selben Paket, nicht das Schema.
- **Geometrie außerhalb dieser Version**: Gekrümmte Wände, geneigte Decken, Geländerelief, Split-Level, gewendelte Treppen. Welche davon reale Nutzer zuerst brauchen, ist unbekannt.
- **Standardmaße**: Die Werte aus §J sind plausibel, nicht recherchiert.
- **Einheiten für andere Regionen**: Das Format ist metrisch. Ob das Interview aus Fuß und Zoll umrechnet oder das Format eine Einheit tragen sollte, wurde nicht betrachtet.
