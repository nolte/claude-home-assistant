# HA-Dashboard: 3D-Wohnungsansicht (Puppenhaus-Grundriss als Dashboard)

Status: draft

## Kontext

Eine Liste von Kacheln zeigt, *was* eine Wohnung meldet — nicht, *wo*. Eine räumliche Ansicht — die Wohnung als dreidimensionales Puppenhaus nach Art einer Lebenssimulation, mit weggeschnittenen Wänden, umschaltbaren Etagen und jedem Sensor, jeder Lampe und jedem Schalter an seinem tatsächlichen Ort — beantwortet „welches Fenster ist offen" und „wo ist es warm" auf einen Blick. Diese Spec definiert dieses Artefakt: eine **3D-Wohnungsansicht**, die ein Modell der Wohnung rendert, Entitäten **frei** im dreidimensionalen Raum platzieren lässt, deren Live-Zustand zeigt und als reguläres Home-Assistant-Dashboard nutzbar ist.

Home Assistant liefert eine native räumliche Card, die **Picture-Elements-Card**: ein Hintergrundbild mit Elementen, die über CSS-`left`/`top`-Prozentwerte positioniert und in der Vorschau des Card-Editors verschoben werden. Sie ist zweidimensional — eine feste, ins Bild eingebackene Kamera, Positionen an dieses Bild gebunden. Ein vorgerendertes 3D-Bild unter Picture-Elements sieht dreidimensional aus, lässt sich aber nicht drehen, kennt keine Wandmodi und verliert jede Platzierung, sobald das Bild aus einem anderen Winkel neu gerendert wird. Die 3D-Wohnungsansicht existiert für die Fälle, die darüber hinauswachsen.

Das Artefakt ist eine **Custom-Lovelace-Card**, die eine Echtzeit-Szene rendert. Es ist bewusst *keine* neue Art von HA-Fläche: Es folgt dem Custom-Card-Kontrakt, lebt in einer normalen View und konsumiert Zustand über die Datenkanäle, die das Frontend für Cards dokumentiert.

Herkunft der Inhalte: Die HA-seitigen Kontrakte (Custom-Card-Lifecycle, grafischer Editor, `config-changed`, Sizing, Panel-View, Picture-Elements-Positionierung, Action-Konfiguration, `/local/`-Auslieferung, Ressourcen-Registrierung, Etagen- und Bereichsmodell, Formatierungs-Helfer) wurden am 2026-12-25 aus der offiziellen Home-Assistant-Doku gelesen und sind als `[R1]`–`[R8]` und `[R15]` zitiert. Die glTF-Koordinatenkonventionen und die Zeigerziel-Größen wurden am selben Tag aus den Spezifikationen von Khronos und W3C gelesen (`[R9]`, `[R10]`). Der Technologie-Stack in §L stützt sich auf das Abhängigkeits-Manifest des Home-Assistant-Frontends selbst und auf die three.js-Quellen (`[R11]`–`[R14]`). Drei Frontend-Verhalten, die die Doku nicht beschreibt — die Registry-Felder auf `hass`, das More-Info-Event und die String-Schlüssel aller Contexts außer `states` — wurden aus dem Frontend-Quelltext gelesen (`[R16]`); sie sind dort, wo sie verwendet werden, als quelltext-belegt markiert, weil Quelltext kein dokumentierter Kontrakt ist. Ein zweiter Durchgang am 2026-12-25 hat die tragenden externen Fakten jeweils gegen eine zweite Quelle geprüft (`[R17]`–`[R21]`), und drei Verhalten wurden durch Versuchsläufe geklärt (`[R22]`). Er hat einen Fehler des ersten Entwurfs korrigiert, der die Lit-Contexts als für Custom-Cards undokumentiert behandelt hatte — die Custom-Card-Seite empfiehlt sie [R1]. Szenenmodell, Platzierungsmodell, Kameraverhalten, Ergonomie-Regeln, Konfigurationsschema und jede Zahl sind **Design-Entscheidungen dieser Spec**; in diesem Repository existiert noch keine Implementierung dieser Spec (belegt: `grep -rliE "floor ?plan|picture-elements|3d|isometric|three\.js" spec --include=en.md` lieferte keine Datei, bevor diese Spec geschrieben wurde, 2026-12-25), daher ist keine Zahl hier durch eine Messung gedeckt — jede ist als vorläufig markiert.

Abgrenzung: Der Einzel-Card-Kontrakt (`setConfig`, `set hass`, Entity-Change-Detection) gehört `ha/lovelace-card-patterns`; der Kontrakt des grafischen Editors `ha/lovelace-card-editor`; die Filterung des Entity-Pickers `ha/lovelace-card-entity-selector`; die Größendeklaration `ha/card-panel-sizing`; die `hass`-Datenkanäle `ha/frontend-data-api`; Custom-Views und Custom-Panels `ha/lovelace-views-panels`; Layout-Antipatterns `ha/lovelace-layout-antipatterns`; der innere Aufbau der Modelldatei — Hierarchie, Benennung, Node-Metadaten, Modell-Budget — `ha/lovelace-3d-home-model`. Diese Spec referenziert sie per Slug und ergänzt nur, was eine 3D-Szene darüber hinaus braucht. Wo sie einer Geschwister-Regel nicht folgen kann, führt §A die Abweichung ausdrücklich auf.

Leser: Autoren der Card und ihres Editors, Skill-Autoren, die eine solche Card scaffolden oder reviewen, und Reviewer, die eine Implementierung an den Akzeptanzkriterien messen.

Quality-Scale-Marker: Lovelace-Cards sind **nicht Teil der HA-Quality-Scale** — das Pattern lebt außerhalb der Skala.

## Ziele

- Die Wohnung als Echtzeit-3D-Puppenhaus-Szene mit spielartiger Kamera rendern: drehen, zoomen, Etagen umschalten, Wände wegschneiden
- Jede Entität an **jedem** Punkt der Szene platzierbar machen — auf dem Boden, an einer Wand, auf einem Möbel oder frei im Raum — ohne Raster, ohne feste Slot-Liste, ohne handeditierte Koordinaten
- Platzierungen gültig halten, wenn das Modell neu exportiert wird oder die Kamera sich bewegt, indem sie im Modellraum statt im Bildschirmraum verankert werden
- Den Live-Zustand der Entitäten in der Szene zeigen (Icons, Werte, echtes Licht, bewegte Türen und Rollläden, Raumtönungen) und jede Platzierung über die Standard-HA-Actions bedienbar machen
- Die Ansicht als Dashboard funktionieren lassen und nicht als Demo: Information in umschaltbaren Ebenen, Auffälliges sofort sichtbar, ein Raum einen Tap entfernt, kein versehentliches Schalten
- Nichts kosten, solange nichts geschieht: keine Frames im Leerlauf, kein Szenen-Code geladen, wo die Card nicht gezeigt wird, ein Modell im Speicher, egal wie viele Cards es zeigen
- Einen Positionierungs-Editor innerhalb des HA-Card-Editors anbieten, wobei YAML eine vollständige und lesbare Repräsentation bleibt
- Ohne WebGL, ohne Zeigegerät und ohne Sicht auf das Canvas benutzbar bleiben

## Nicht-Ziele

- Erstellung des 3D-Modells — Modellierwerkzeuge, Grundriss-Erfassung und Texturierung liegen vor dieser Spec; sie beginnt bei einer exportierten Modelldatei, deren verlangter Aufbau in `ha/lovelace-3d-home-model` definiert ist
- Vorgerenderte Bild-Grundrisse auf der nativen Picture-Elements-Card — nativ von HA unterstützt; §A benennt, wann das die richtige Wahl ist, und endet dort
- Indoor-Ortung von Personen oder Geräten (BLE-Trilateration, UWB, mmWave-Zielverfolgung) — die Ansicht darf eine von einem Sensor gemeldete Position *anzeigen*, sie berechnet keine
- Ein Funktionsumfang für Raum-, Geräte- oder Energiemanagement — die Ansicht visualisiert und löst aus; Automationslogik bleibt in HA
- Darstellung in Augmented oder Virtual Reality
- Ein zweiter Render-Pfad — §L benennt einen Stack; alternative Szenenbibliotheken und ein WebGPU-Renderer werden hier nicht spezifiziert
- Bundler-Konfiguration im Detail — §L beschränkt die *Ausgabe* des Builds, nicht dessen Konfigurationsdatei
- Eine Änderung der Portfolio-Regeln für gewöhnliche Cards — die Geschwister-Specs behalten ihre Regeln; §A deklariert Ausnahmen nur für diese Card
- Ein Custom-Panel oder eine Custom-View als Auslieferungsform — siehe `ha/lovelace-views-panels`, wenn eine Sidebar-Seite gewünscht ist; die Szenen-Komponente darf dort wiederverwendet werden, diese Spec spezifiziert aber die Card
- Distribution und Release der Card (HACS, Versionierung) — hier nicht spezifiziert

## Anforderungen

### A. Auslieferungsform, Stufen-Entscheidung und deklarierte Abweichungen

- **SOLLTE [SHOULD]** in der Dokumentation der Card die native Picture-Elements-Card für den Fall empfehlen, dass ein fester Blickwinkel genügt, Platzierungen nur zwei Koordinaten brauchen und weder Wand- noch Etagen-Umschaltung gewünscht ist — diese Card positioniert Elemente über CSS-`left`/`top` und unterstützt das Verschieben in der Editor-Vorschau ohne eigenen Code [R4]
- **MUSS [MUST]** die 3D-Wohnungsansicht als Custom-Lovelace-Card ausliefern: ein Custom Element, referenziert als `type: custom:<name>` [R1]
- **MUSS [MUST]** die Card mit `type` und `name` in `window.customCards` registrieren, damit sie im Card-Picker erscheint, und `getStubConfig` bereitstellen, damit eine frisch hinzugefügte Card etwas Sinnvolles rendert, bevor ein Modell konfiguriert ist [R1]
- **DARF NICHT [MUST NOT]** ein Custom-Panel, eine Custom-View oder eine Custom-Integration voraussetzen, damit die Card funktioniert — das als Dashboard-Ressource registrierte Frontend-Modul genügt [R3]
- **KANN [MAY]** zusammen mit einer Integration ausgeliefert werden, die Modul und Modell bereitstellt; in diesem Fall **MUSS [MUST]** die Card weiterhin funktionieren, wenn sie als einfache Ressource geladen wird
- **MUSS [MUST]** die minimal unterstützte Home-Assistant-Version in ihrer Dokumentation deklarieren und **MUSS [MUST]** jedes `hass`-Mitglied, das neuer als diese Version oder nicht Teil des dokumentierten Kontrakts ist, vor der Verwendung per Feature-Detection prüfen

**Deklarierte Abweichungen.** Die Card ist konform zu den unter Abgrenzung genannten Geschwister-Specs, mit Ausnahme der folgenden Regeln. Jede Geschwister-Spec trägt einen Gegenverweis auf diese Liste. Jede Regel jener Specs, die hier nicht aufgeführt ist, gilt unverändert.

| Geschwister-Spec | Regel dort | Was diese Card stattdessen tut | Grund |
| --- | --- | --- | --- |
| `ha/lovelace-card-patterns` | Card ist eine `HTMLElement`-Subklasse, kein Lit; Shadow-Root von Hand angehängt | Card und Editor sind Lit-Elemente; Lit hängt die Shadow-Root an (§L) | Die Card hat Dutzende reaktive Bedienelemente und einen Editor; das HA-Frontend selbst ist Lit [R11] |
| `ha/lovelace-card-patterns` | Card-Datei unter `custom_components/<domain>/www/`, von der Integration auto-registriert; der Nutzer fügt nie von Hand eine Ressource hinzu | Die Card ist eine einfache Dashboard-Ressource [R3]; Auto-Registrierung gilt nur, wenn eine Integration sie ausliefert | Die Card gehört zu keiner Integration |
| `ha/lovelace-card-patterns`, `ha/lovelace-card-editor` | Elementnamen tragen das Integrations-Domain-Präfix | Elementnamen tragen das feste Präfix `home-3d-` (`home-3d-view`, `home-3d-view-editor`) | Es gibt keine Integrations-Domain |
| `ha/lovelace-card-entity-selector` | Jeder Entity-Selector filtert mindestens nach der eigenen Integration | Entity-Selectors filtern nach den Entitäts-Domains, die zur gewählten Platzierungsart passen (§E) | Die Card platziert Entitäten jeder Integration |
| `ha/card-panel-sizing` R3 | Eine deterministische Card liefert `min_rows: rows` | `min_rows` ist die kleinste brauchbare Szenenhöhe, unterhalb des Default-`rows` (§H) | Die Szene skaliert mit ihrer Box; es gibt keinen Inhalt, den eine kleinere Box abschneiden würde |

### B. Szenenmodell (die Wohnung)

- **MUSS [MUST]** die Wohnung aus einem glTF-2.0-Asset im binären `.glb`-Container laden, per URL in der Card-Konfiguration referenziert
- **MUSS [MUST]** mehrere Modelldateien in einer Card akzeptieren — typischerweise eine Wohnung und ihren Garten (`ha/lovelace-3d-home-model` §J) —, aufgeführt unter `models` (§N), jede für sich geladen, gecacht und größengeprüft. Eine Datei der Art `dwelling` definiert das Bezugssystem der Szene; eine Gartendatei wird so platziert, dass die von ihr angegebene `dwelling`-Lage mit der Wohnung zusammenfällt, sofern die Konfiguration keine Lage vorgibt
- **MUSS [MUST]** die Konfiguration einen Node als `<Modell-Schlüssel>/<Node-Name>` adressieren lassen und den bloßen Node-Namen akzeptieren, wo er unter den geladenen Dateien eindeutig ist; ein mehrdeutiger bloßer Name wird im Editor gemeldet und in der Ansicht übersprungen, wie ein fehlender Node
- **MUSS [MUST]** das Modell in glTF-Konventionen interpretieren: rechtshändig, `+Y` oben, alle Längen in Metern [R9] — und **DARF NICHT [MUST NOT]** eine zweite Einheit oder eine card-spezifische Hochachse einführen
- **MUSS [MUST]** **benannte Nodes** als öffentliche Schnittstelle des Modells behandeln: Jeder Node, auf den die Konfiguration verweist, wird über seinen glTF-Node-Namen adressiert, nie über Index oder Mesh-Reihenfolge. Der Loader kann einen Namen beim Laden verändern — er ersetzt oder entfernt Zeichen und hängt an einen wiederholten Namen ein Suffix — und bewahrt das Original in `userData.name` (beobachtet mit three.js 0.188.0 [R22]); die Card **MUSS [MUST]** gegen den Originalnamen abgleichen
- **MUSS [MUST]** jedes gültige `.glb` akzeptieren, gleich welcher Konformitätsstufe aus `ha/lovelace-3d-home-model`: Ein Modell ohne die Metadaten jener Spec wird als reine Geometrie gerendert, und jede Rolle stammt aus der Konfiguration (§N `nodes`)
- **MUSS [MUST]** die Rolle eines Nodes seinem `extras.ha.role` oder der Konfiguration entnehmen und **DARF NICHT [MUST NOT]** eine Rolle allein aus einem Namenspräfix ableiten
- **MUSS [MUST]** die Modell-Metadaten wie folgt konsumieren; die Konfiguration überschreibt jeden Wert, den das Modell angibt:

| Metadaten (`ha/lovelace-3d-home-model` §E) | Verwendung in der Card |
| --- | --- |
| `role: floor`, `level` | Einträge und Reihenfolge des Etagen-Umschalters (§C) |
| `floor.height` | Höhe von „Wände oben"; Bezug für die Clipping-Höhe der anderen Wandmodi |
| `floor_id`, `area_id` | Name und Icon aus den HA-Registries; Umfang von Massenplatzierung (§E) und Raum-Fokus (§M) |
| `room.label` | Raumname, wenn kein Bereich gebunden ist |
| `role: wall`, `exterior` | Wandmodi und Schnitt (§C); Außenwände **KANN [MAY]** die Card anders behandeln als Innenwände |
| `role: slab` | Fläche für Zonen-Tönungen und für das Ziehen von Platzierungen (§E) |
| `role: ceiling`, `role: roof` | Außerhalb von „Wände oben" ausgeblendet (§C) |
| `motion` an Tür, Fenster, Behang | Standardbewegung einer `object`-Platzierung (§D) |
| `entity_id` an Pflanze, Beet | Implizite `object`-Platzierung (§D); Tönung und Auffälligkeit folgen der Entität |
| `slab.surface`, `plant.form`, `plant.species`, `bed.bed_type` | Beschreibung des Elements in der Nicht-Canvas-Liste (§J) und im Editor |
| `entity_id` an Tür, Fenster, Behang | Implizite `object`-Platzierung (§D) |
| `role: anchor`, `suggest`, `entity_id` | Einrastziel im Editor; implizite Platzierung, wenn `entity_id` vorhanden ist (§D) |
| `north_offset_deg` | Ausrichtung sonnenabhängiger Beleuchtung (§F) |
| `kind`, `dwelling` (in einer Gartendatei) | Platzierung mehrerer Dateien in einer Szene |

- **MUSS [MUST]** Etagen- und Bereichsnamen aus den Registry-Daten des Frontends lesen: zuerst aus den Contexts `floors` und `areas` — als verfügbare Contexts dokumentiert [R2], ihre String-Schlüssel quelltext-belegt [R16] — und andernfalls aus `hass.floors` und `hass.areas`, die nur quelltext-belegt sind (vorhanden im `HomeAssistant`-Typ des Frontends [R16]; auf der Frontend-Data-Seite nicht genannt [R2]). Die Card **MUSS [MUST]** funktionieren, wenn keines von beiden antwortet, und fällt dann auf das `label` des Modells und auf den Node-Namen zurück
- **MUSS [MUST]** weiter funktionieren, wenn ein referenzierter Node im Modell fehlt: Die betroffene Bindung wird im Editor gemeldet und in der Ansicht übersprungen, der Rest der Szene rendert
- **MUSS [MUST]** einen Ladezustand zeigen, während das Asset lädt und geparst wird, und einen lesbaren Fehlerzustand, wenn das scheitert — nie eine leere Card
- **MUSS [MUST]** eine Modelldatei, die größer als das konfigurierte Limit ist — vorläufiger Default 25 MB —, mit dem Fehlerzustand ablehnen, bevor sie geparst wird
- **MUSS [MUST]** pro URL ein geparstes Modell für die gesamte Seite halten und es zwischen allen Card-Instanzen und dem Editor-Viewport teilen; es wird freigegeben, wenn keine Instanz es für eine Karenzzeit genutzt hat — vorläufiger Default 30 Sekunden —, sodass ein View-Wechsel und die Rückkehr weder erneut laden noch erneut parsen
- **DARF NICHT [MUST NOT]** das Modell bei einem State-Update, einem Resize oder einer Kamerabewegung abrufen oder parsen

### C. Kamera und Puppenhaus-Darstellung

- **MUSS [MUST]** eine um die Wohnung kreisende Kamera mit Rotation, Zoom und Pan bereitstellen, jeweils so begrenzt, dass die Kamera weder unter den Boden gerät noch das Modell aus dem Blick verliert
- **MUSS [MUST]** zusätzlich zum freien Kreisen die Rotation in Viertelumdrehungen als explizites Bedienelement anbieten, sodass die vier klassischen Puppenhaus-Ansichten eine Aktion entfernt sind
- **MUSS [MUST]** einen Etagen-Umschalter anbieten, wenn mehr als eine Etage gebunden ist: Die Auswahl einer Etage zeigt sie und alles darunter und blendet jedes Stockwerk darüber aus
- **MUSS [MUST]** die Etagen aller geladenen Dateien in einer Reihenfolge nach `level` ordnen und Etagen gleichen Levels zusammen zeigen, sodass das Gelände eines Gartens mit dem Erdgeschoss der Wohnung erscheint
- **MUSS [MUST]** fünf Wandmodi anbieten: **Wände oben** (volle Höhe), **Schnitt** (Wände zwischen Kamera und Innenraum abgesenkt, die übrigen erhalten), **Wände halb** (jede Wand auf halbe Höhe abgesenkt), **Wände transparent** (jede Wand am Sockel massiv und darüber durchscheinend) und **Wände unten** (alle Wände auf einen niedrigen Umriss abgesenkt)
- **MUSS [MUST]** eine Wand absenken, indem sie samt allem, was an ihr hängt, auf einer Höhe **abgeschnitten** wird (Clipping), und **DARF NICHT [MUST NOT]** sie durch Skalierung absenken — Skalierung würde die an der Wand hängenden Türen, Fenster und Platzierungen verzerren
- **MUSS [MUST]** den Schnitt neu berechnen, wenn die Kamera rotiert, damit der Innenraum von jeder Seite sichtbar bleibt
- **MUSS [MUST]** in „Wände halb" jede Wand der gewählten Etage auf die Hälfte der `height` dieser Etage absenken, Innen- wie Außenwände und unabhängig von der Kamera — der Modus soll einen freien Einblick in alle Räume zugleich geben, während die Wände weiterhin als Wände lesbar und Türen und Fenster erkennbar bleiben; eine Platzierung, die oberhalb der Schnittkante verankert ist, **MUSS [MUST]** an ihrer Position sichtbar bleiben
- **MUSS [MUST]** in „Wände transparent" jede Wand der gewählten Etage in zwei Teilen zeichnen, geteilt auf einer Sockelhöhe von 0,50 m über dem Boden: darunter deckend, sodass der Grundriss als massive Wände lesbar ist, und darüber bis zur vollen Höhe durchscheinend, sodass die Räume dahinter sichtbar bleiben, während Türen, Fenster und Wandhöhen erkennbar bleiben; was an der Wand hängt, wird auf derselben Höhe geteilt, und der durchscheinende Teil **DARF NICHT [MUST NOT]** eine Platzierung verdecken oder einen Tap auf eine dahinterliegende blockieren
- **MUSS [MUST]** Decken und Dächer der gewählten Etage in jedem Wandmodus außer „Wände oben" ausblenden
- **SOLLTE [SHOULD]** standardmäßig den Schnitt und eine Schrägansicht von oben verwenden — das ist die Darstellung, die das Ziel „Puppenhaus" beschreibt
- **MUSS [MUST]** die Konfiguration Kamera-Presets benennen lassen — Ausrichtung, Distanz, Ziel, Etage und Wandmodus (§N `views`) — und eines als Startansicht wählen lassen; ohne Preset berechnet die Card eine Übersicht, die das ganze Modell einfasst
- **SOLLTE [SHOULD]** ein Bedienelement „Ansicht zurücksetzen" anbieten, das zur Startansicht zurückkehrt
- **KANN [MAY]** nach einer konfigurierbaren Leerlaufzeit zur Startansicht zurückkehren, was zu unbeaufsichtigten Wand-Displays passt
- **MUSS [MUST]** Kamera- und Wandübergänge nur animieren, wenn der Nutzer keine reduzierte Bewegung angefordert hat (`prefers-reduced-motion`); bei reduzierter Bewegung erfolgt der Wechsel sofort

### D. Platzierungsmodell (freie Positionierung)

Eine **Platzierung** bindet eine Entität an einen Anker in der Szene und an eine visuelle Repräsentation. Die normativen Schlüssel stehen in §N.

- **MUSS [MUST]** den Anker einer `marker`-, `label`- oder `light`-Platzierung als Position aus drei reellen Zahlen in Metern ausdrücken — jeder Punkt im Volumen der Szene ist ein zulässiger Anker; das Modell beschränkt Platzierungen nicht auf ein Raster, auf Oberflächen, auf Räume oder auf eine vordefinierte Slot-Liste
- **MUSS [MUST]** die Position **relativ zu einem benannten Node** (`relative_to`) speichern und nie in Bildschirmpixeln, View-Prozenten oder kameraabhängigen Koordinaten. Fehlt `relative_to`, ist der Bezug der `floor`-Node der Platzierung; fehlt auch dieser, ist es die einzige Etage des Modells — eine Konfiguration für ein Modell mit mehreren Etagen **MUSS [MUST]** eines von beiden angeben
- **MUSS [MUST]** unterstützen, dass `relative_to` auf einen beliebigen benannten Node zeigt, sodass eine Platzierung mit einem beweglichen Objekt mitfährt (ein Sensor am Türblatt folgt der Tür beim Öffnen)
- **MUSS [MUST]** das Stockwerk einer Platzierung aus ihrem `floor` oder aus der Etage oberhalb ihres `relative_to`- oder Ziel-Nodes ableiten, damit der Etagen-Umschalter aus §C sie mit ihrem Stockwerk ausblendet
- **MUSS [MUST]** Positionsstabilität genau so weit zusagen, wie das Modell es tut: Eine Platzierung behält ihren physischen Ort, wenn die Kamera sich bewegt und wenn das Modell mit denselben Node-Namen **und** unveränderten Node-Bezugssystemen neu exportiert wird (`ha/lovelace-3d-home-model` §B)
- **KANN [MAY]** pro Platzierung eine Orientierung und eine Skalierung speichern, für Repräsentationen, bei denen sie sichtbar sind (ein gerichteter Spot, das Sichtfeld einer Kamera, ein Wandpanel)
- **MUSS [MUST]** die Entität per `entity_id` referenzieren; Gerät, Bereich und Label werden aus der Entität aufgelöst, nicht redundant gespeichert
- **MUSS [MUST]** mehrere Platzierungen für dieselbe Entität zulassen (eine Deckenlicht-Gruppe mit vier Leuchten) und mehrere Entitäten am selben Anker
- **MUSS [MUST]** diese Repräsentationsarten unterstützen, pro Platzierung gewählt:
  - **marker** — ein Icon, das stets zur Kamera zeigt, eingefärbt nach Zustand
  - **label** — ein Zustands- oder Attributwert als Text, optional mit Name
  - **light** — eine echte Lichtquelle in der Szene, deren Intensität und Farbe einer Licht-Entität folgen
  - **object** — eine Bindung eines benannten Modell-Nodes an den Entitätszustand: Sichtbarkeit, Farbe oder Emission oder Bewegung
  - **zone** — eine Tönung über der Bodenfläche eines Raums, getrieben von einem Zustand (Präsenz, Temperatur, Luftqualität)
- **MUSS [MUST]** das Ziel einer `object`- oder `zone`-Platzierung per `node` adressieren; diese beiden Arten haben keine `position`
- **MUSS [MUST]** ein `object` über einen **Öffnungsgrad** zwischen `0` (die Ruhepose des Nodes) und `1` (die volle `range` seiner `motion`) bewegen, wobei `motion` aus dem Modell stammt und eine `motion` in der Platzierung die des Modells vollständig ersetzt
- **MUSS [MUST]** den Öffnungsgrad wie folgt aus der Entität ableiten, sofern die Platzierung nichts anderes sagt (§N `drive`): ein numerisches Positions-Attribut, wo die Entität eines hat, skaliert auf `0`–`1`; sonst `1` für die Zustände `on` und `open`, `0` für `off` und `closed`. Bei einem Node, dessen Modell-Metadaten die offene Stellung als Ruhepose angeben, wird der Grad invertiert
- **MUSS [MUST]** für jeden Modell-Node, der eine `entity_id` trägt und auf den keine Platzierung in der Konfiguration verweist, eine **implizite Platzierung** erzeugen: Ein Anker ergibt die Art, die sein `suggest` nahelegt (`light` → `light`, `sensor` → `label`, alles andere → `marker`), eine Tür, ein Fenster, ein Behang, eine Pflanze oder ein Beet ergibt `object`
- **MUSS [MUST]** die Konfiguration eine implizite Platzierung ersetzen lassen (eine Platzierung mit `anchor:` oder `node:`, die denselben Node nennt) oder unterdrücken lassen (`hidden: true` an einer solchen Platzierung)
- **MUSS [MUST]** Marker- und Label-Größen über Zoomstufen hinweg auf dem Bildschirm konstant halten, innerhalb eines konfigurierten Minimums und Maximums, damit sie bei entfernter Kamera lesbar bleiben und bei naher Kamera die Szene nicht verschlucken
- **MUSS [MUST]** einen Marker sichtbar halten, wenn Szenengeometrie ihn verdecken würde, sofern die Platzierung nicht `occlusion: true` setzt; ein versteckter Sensor ist genau der Fehlerfall, den diese Ansicht verhindern soll
- **SOLLTE [SHOULD]** überlappende Marker durch Clustern oder Versetzen auflösen, statt sie übereinander zu zeichnen
- **MUSS [MUST]** das Konfigurationsschema mit einem expliziten Integer-Feld versionieren und **MUSS [MUST]** eine nicht unterstützte Version in `setConfig` mit einer Fehlermeldung ablehnen, die die unterstützte Version nennt — HA rendert den geworfenen Fehler als Error-Card [R1]

### E. Positionierungs-Editor

- **MUSS [MUST]** über `getConfigElement` einen grafischen Editor bereitstellen, konform zu `ha/lovelace-card-editor`, und jede Änderung durch Dispatch von `config-changed` mit der vollständigen neuen Konfiguration melden [R1]
- **MUSS [MUST]** einen interaktiven Viewport der Szene **innerhalb des Editor-Elements** einbetten. Die Vorschau einer Custom-Card hat keinen dokumentierten Weg, Zeiger-Interaktion an ihren Editor zurückzumelden: Die Custom-Card-Seite [R1] dokumentiert `getConfigElement`, `getStubConfig` und `config-changed` und keinen Kanal von der Vorschau zum Editor, und der native Picture-Elements-Editor setzt sein Vorschau-Ziehen [R4] über ein internes Bridge-Objekt des Frontends um (`PictureElementsEditorBridge` im Quelltext des Editors [R18]), nicht über ein öffentliches Event. Dieser Mechanismus steht einer Custom-Card daher **nicht** zur Verfügung
- **MUSS [MUST]** das Anlegen einer Platzierung erlauben, indem der Nutzer eine Entität wählt und dann auf die Szene zeigt: Der angezeigte Oberflächenpunkt wird zum Anker
- **MUSS [MUST]** das Verschieben einer bestehenden Platzierung per Ziehen erlauben; das Ziehen folgt standardmäßig der Oberfläche unter dem Zeiger (Bodenfläche, Wand, Möbel) und behält das `relative_to` der Platzierung bei, wobei der neue Punkt in das Bezugssystem dieses Nodes umgerechnet wird
- **MUSS [MUST]** erlauben, eine Platzierung von jeder Oberfläche zu lösen — über einen Höhengriff oder ein Achsen-Gizmo —, damit Anker frei im Raum (eine Pendelleuchte, ein Deckensensor bei ausgeblendeter Decke) erreichbar sind
- **MUSS [MUST]** die drei Koordinaten des Ankers als editierbare Zahlenfelder in Metern zeigen, damit ein exakter Wert eingetippt werden kann
- **MUSS [MUST]** die Tastatur-Justierung der gewählten Platzierung entlang jeder Achse unterstützen, mit einem feinen und einem groben Schritt
- **KANN [MAY]** Einrasten (auf eine Schrittweite, auf Oberflächen, auf Modell-Anker, auf andere Platzierungen) als Option anbieten; das Einrasten **MUSS [MUST]** abschaltbar sein, denn freie Positionierung ist die Anforderung
- **MUSS [MUST]** **Massenplatzierung** anbieten: Für jeden an einen HA-Bereich gebundenen Raum listet der Editor die Entitäten dieses Bereichs, die noch keine Platzierung haben, und platziert die ausgewählten in einem Schritt — an einem Modell-Anker, dessen `suggest` zur Domain der Entität passt, sofern einer frei ist, sonst über die Bodenfläche des Raums verteilt. Die Zuordnung von Entität zu Bereich stammt aus den Registry-Daten `entities` und `devices`, bezogen wie in §B (zuerst Contexts, dann `hass`-Felder); ohne sie ist die Liste leer und die Funktion ausgeblendet
- **MUSS [MUST]** den Entity-Picker nach den Domains filtern, die zur gewählten Art passen (`light` für die Art `light`; jede Domain für `marker` und `label`), und die benannten Nodes des Modells als Auswahlliste anbieten, wo immer die Konfiguration einen Node-Namen erwartet; **SOLLTE [SHOULD]** die Auswahl eines Nodes durch Zeigen im Viewport erlauben
- **MUSS [MUST]** jede Platzierung auflisten, einschließlich impliziter und solcher, deren Entität oder Node nicht mehr existiert, und dem Nutzer Reparatur, Überschreiben oder Löschen ermöglichen
- **SOLLTE [SHOULD]** Rückgängig und Wiederholen für Platzierungs-Änderungen innerhalb einer Editor-Sitzung anbieten
- **MUSS [MUST]** eine Konfiguration ausgeben, die als YAML vollständig und lesbar ist: keine opaken Blobs, kein reiner Editor-Zustand, Koordinaten auf Millimeter gerundet
- **MUSS [MUST]** eine vollständig von Hand geschriebene Konfiguration akzeptieren; der Editor ist eine Erleichterung, nicht der einzige Weg

### F. Live-Zustand

- **MUSS [MUST]** den Entitätszustand aus dem `states`-Context beziehen, angefordert über das Event `context-request` mit dem Schlüssel `states` und gesetztem `subscribe` — so, wie die Custom-Card-Seite es empfiehlt [R1] —, das Abonnement freigeben, wenn die Card getrennt wird, und **MUSS [MUST]** Entity-Change-Detection gemäß `ha/lovelace-card-patterns` anwenden: Nur Platzierungen, deren State-Objekt sich geändert hat, werden aktualisiert. Die `hass`-Property bleibt der Kanal für Service-Aufrufe und Formatter [R2] und der Fallback für Zustand, wenn kein Context-Provider antwortet
- **DARF NICHT [MUST NOT]** bei einem State-Update die Szene neu aufbauen, das Modell neu laden oder die Kamera zurücksetzen
- **MUSS [MUST]** bedarfsgesteuert rendern: Ein Frame wird gezeichnet, wenn sich Zustand, Kamera, Größe oder eine Animation geändert hat, und es läuft keine Render-Schleife, solange sich nichts ändert — ein Dashboard ist die meiste Zeit statisch, und das Gerät läuft womöglich tagelang
- **MUSS [MUST]** Zustandsänderungen bündeln: Wie viele Entitäten sich innerhalb eines Display-Frames auch ändern, die Szene wird dafür höchstens einmal aktualisiert und gezeichnet
- **DARF NICHT [MUST NOT]** für eine Platzierung aktualisieren oder zeichnen, die nicht sichtbar ist — auf einer ausgeblendeten Etage oder in einer ausgeblendeten Ebene (§M)
- **MUSS [MUST]** Zustandswerte und Entitätsnamen über die Frontend-Formatter formatieren (`hass.formatEntityState`, `hass.formatEntityAttributeValue`, `hass.formatEntityName`), statt Wert und Einheit von Hand zusammenzusetzen [R2]; `formatEntityName` ist jung (`ha/frontend-data-api` hält es als verfügbar seit HA 2026.4 fest, ebenso der Developer-Blog [R20]), daher **MUSS [MUST]** die Card auf das Attribut `friendly_name` der Entität zurückfallen, wenn es fehlt
- **MUSS [MUST]** `unavailable` und `unknown` für jede Repräsentationsart sichtbar von jedem regulären Zustand unterscheiden
- **MUSS [MUST]** eine Platzierung, deren Entität nicht existiert, in der Ansicht als sichtbaren Warn-Marker und im Editor als Fehlereintrag rendern — nie als stille Lücke und nie als geworfene Exception
- **MUSS [MUST]** eine **light**-Platzierung aus der Licht-Entität treiben: aus bedeutet kein Beitrag, an bedeutet ein Beitrag, skaliert mit der Helligkeit und getönt mit der Farbe der Entität, wenn sie eine meldet
- **MUSS [MUST]** die **Anzahl** der Lichtquellen in der Szene konstant halten, solange die Ansicht gezeigt wird: Ein ausgeschaltetes Licht hat Intensität null, es wird nicht entfernt. three.js kompiliert seine Material-Programme für eine gegebene Anzahl von Lichtern [R12], [R19], das Hinzufügen oder Entfernen eines Lichts bei jedem Schaltvorgang würde also Shader neu kompilieren und den Frame stocken lassen
- **MUSS [MUST]** Licht-Platzierungen aus einem festen Pool echter Lichtquellen bedienen — vorläufiger Default 8 —, zugewiesen an die Platzierungen, die am meisten zur sichtbaren Etage beitragen, und jede weitere Licht-Platzierung als emissives Leuchten ohne Beleuchtungswirkung rendern
- **MUSS [MUST]** eine Tönung oder eine Emissionsänderung auf eine Material-Instanz anwenden, die allein zu diesem Node gehört, und ein geteiltes Material vorher klonen, damit das Tönen eines Raums nie einen anderen umfärbt
- **MUSS [MUST]** ein `object` nur als **Übergang** zwischen zwei Öffnungsgraden animieren, und nur unter der Reduced-Motion-Regel aus §C
- **KANN [MAY]** Daueranimation (ein drehender Ventilator) als Opt-in pro Platzierung anbieten; sie **MUSS [MUST]** standardmäßig aus sein, **MUSS [MUST]** stoppen, solange die Card nicht sichtbar ist, und **MUSS [MUST]** gedeckelt sein — vorläufiger Default 15 Frames pro Sekunde —, weil sie die eine Funktion ist, die bedarfsgesteuertes Rendern aushebelt
- **KANN [MAY]** die Umgebungsbeleuchtung aus der Sonnen-Entität ableiten, sodass die Szene nachts abdunkelt und die Wirkung der Lampen sichtbar wird
- **MUSS [MUST]** einen Zustand über ein in der Konfiguration deklariertes Mapping auf eine Farbe abbilden (§N `state_colors`, `states`); die Defaults **MUSS [MUST]** ihre Farben dem aktiven HA-Theme entnehmen, damit die Ansicht dem hellen und dunklen Modus folgt

### G. Interaktion

- **MUSS [MUST]** `tap_action`, `hold_action` und `double_tap_action` pro Platzierung mit der Standard-Action-Konfiguration unterstützen — `more-info`, `toggle`, `perform-action`, `navigate`, `url`, `assist`, `none`, einschließlich `confirmation` [R5]
- **MUSS [MUST]** `hold_action` standardmäßig auf `more-info` setzen und `tap_action` für schaltbare Entitäten auf `toggle` und sonst auf `more-info` [R5] — mit der folgenden Ausnahme
- **MUSS [MUST]** `tap_action` standardmäßig auf `more-info` und nie auf `toggle` setzen für die Domains `lock` und `alarm_control_panel` sowie für Covers der Device-Classes `garage`, `gate` und `door`: Eine räumliche Ansicht lädt zum Tippen ein, und ein verirrter Tap darf kein Haus öffnen. Der Nutzer kann weiterhin `toggle` konfigurieren und **SOLLTE [SHOULD]** dann `confirmation` angeboten bekommen
- **MUSS [MUST]** service-aufrufende Actions über `hass.callService` ausführen [R2]
- **MUSS [MUST]** den More-Info-Dialog öffnen, indem vom Card-Element das Event `hass-more-info` mit der Entity-ID dispatcht wird, bubbling und composed — der Mechanismus, den der eigene Action-Handler des Frontends nutzt und auf den das Wurzelelement des Frontends hört (quelltext-belegt [R16], [R18]; in der Developer-Doku nicht genannt [R1], [R2]). Weil das kein dokumentierter Kontrakt ist, **MUSS [MUST]** eine Implementierung ihn erneut gegen den Frontend-Quelltext verifizieren, wenn sie ihre minimale HA-Version anhebt
- **MUSS [MUST]** einen Tap auf eine Platzierung von einer Kamerageste unterscheiden: Ein Zeiger, der sich vor dem Loslassen um mehr als eine Schwelle bewegt — vorläufiger Default 8 CSS-Pixel —, ist ein Kamera-Drag und löst keine Action aus
- **MUSS [MUST]** jeder bedienbaren Platzierung ein Zeigerziel von mindestens 24 mal 24 CSS-Pixeln geben und **SOLLTE [SHOULD]** ihr mindestens 44 mal 44 CSS-Pixel geben, unabhängig von der gezeichneten Marker-Größe und von der Zoomstufe [R10]
- **MUSS [MUST]** anzeigen, auf welcher Platzierung der Zeiger oder der Tastaturfokus liegt, bevor die Action auslöst
- **DARF NICHT [MUST NOT]** aus dem Editor-Viewport heraus eine Action auslösen — im Editor wählt und zieht das Zeigen

### H. Dashboard-Integration

- **MUSS [MUST]** als einzige Card einer **Panel-View** nutzbar sein, die genau eine Card in voller Breite rendert und keine Badges kennt [R6]
- **MUSS [MUST]** ihre Größe als **deterministische** Card im Sinne von `ha/card-panel-sizing` deklarieren: Die Höhe folgt aus der Konfiguration, nicht aus dem Inhalt
- **MUSS [MUST]** aus `getGridOptions` ein numerisches `rows` aus der Konfiguration (§N `rows`, vorläufiger Default 8), `columns: 12`, `min_columns: 6` und `min_rows: 4` zurückgeben [R1]; in der Sections-View füllt die Szene die Grid-Zelle, die sie erhält
- **MUSS [MUST]** aus `getCardSize` die Höhe der Card geteilt durch 50 Pixel, aufgerundet, zurückgeben [R1]; in Masonry-Views und Stacks folgt die Höhe aus dem konfigurierten `aspect_ratio` und der Breite der Card
- **MUSS [MUST]** `height: fill` für Panel-Views anbieten, bei dem die Card statt eines Seitenverhältnisses die Höhe des Viewports einnimmt, die unterhalb des Dashboard-Headers bleibt
- **DARF NICHT [MUST NOT]** eine Pixelhöhe hart kodieren
- **MUSS [MUST]** ihrem Container folgen: Das Canvas passt sich der Card an (beobachtet, nicht gepollt), behält das Kameraziel und zeigt nie einen gestreckten Frame
- **MUSS [MUST]** das Rendern stoppen, solange die Card nicht sichtbar ist (eine andere View wird gezeigt, der Tab ist verborgen), und **MUSS [MUST]** ihren Rendering-Kontext und ihre GPU-Buffer in `disconnectedCallback` freigeben und in `connectedCallback` aus dem geteilten geparsten Modell aus §B neu erzeugen
- **MUSS [MUST]** ein Scheitern beim Erwerb eines WebGL-Kontexts — Browser begrenzen, wie viele eine Seite halten darf (Chromium: 16 pro Renderer-Prozess, 8 auf Android; WebKit: 16; jenseits des Limits geht der älteste Kontext verloren [R21] — ein Android-Wand-Tablet erreicht es mit acht Szenen) — mit dem Fallback aus §J behandeln und **MUSS [MUST]** sich von einem verlorenen Kontext erholen, indem die Szene ohne Neuladen der Seite wiederhergestellt wird
- **MUSS [MUST]** das Scrollen der Seite intakt lassen, wo die Card eine von mehreren ist: Außerhalb einer Panel-View scrollt ein Mausrad oder ein vertikales Ein-Finger-Ziehen über der Card das Dashboard, bis der Nutzer die Szene durch Antippen aktiviert hat; die Aktivierung endet, wenn der Nutzer außerhalb tippt oder Escape drückt. In einer Panel-View übernimmt die Szene diese Gesten sofort. Das Verhalten ist konfigurierbar (§N `gestures`)
- **MUSS [MUST]** Hintergrund-, Text- und Akzentfarben dem aktiven HA-Theme entnehmen und einem Theme-Wechsel folgen, ohne das Modell neu zu laden
- **MUSS [MUST]** die Bedienelemente auf dem Bildschirm in Telefonbreite bedienbar halten und **KANN [MAY]** sie dort in ein einzelnes Menü einklappen
- **KANN [MAY]** einen Anzeigemodus ohne Bedienelemente für wandmontierte Displays anbieten
- **MUSS [MUST]** View-Zustand, den der Nutzer zur Laufzeit ändert (Etage, Wandmodus, Kamera, Ebenen-Sichtbarkeit), nur lokal für die Sitzung halten; die Konfiguration ändert sich ausschließlich über den Editor

### I. Performance und Geräte-Budget

Jede Zahl in diesem Abschnitt ist **vorläufig**: ein Start-Budget, gewählt für ein Wand-Tablet der Mittelklasse, kein Ergebnis. Es existiert keine Implementierung, an der gemessen werden könnte (siehe Kontext); eine Implementierung **MUSS [MUST]** sie durch gemessene Werte für ihre Referenzgeräte ersetzen und die Messung festhalten.

- **MUSS [MUST]** in der Dokumentation der Card eine Referenz-Geräteklasse deklarieren und dafür das Modell-Budget aus `ha/lovelace-3d-home-model` §H übernehmen; jene Spec besitzt die Modell-Zahlen
- **MUSS [MUST]** im Editor warnen, wenn das geladene Modell das Budget überschreitet, mit den gemessenen Werten
- **MUSS [MUST]** die Render-Auflösung unabhängig von der Device-Pixel-Ratio deckeln — vorläufiger Default: eine Pixel-Ratio von höchstens 2
- **SOLLTE [SHOULD]** während Kamerabewegungen auf dem Referenzgerät 30 Frames pro Sekunde erreichen und **MUSS [MUST]** im Leerlauf auf null gerenderte Frames zurückkehren (§F)
- **MUSS [MUST]** die Zahl gleichzeitig gezeigter Marker und Labels innerhalb eines Budgets halten — vorläufiger Default 60 — durch Clustern und durch Ebenen (§M); das Positionieren von DOM-Elementen in jedem Frame während einer Kamerabewegung ist nach den Lichtern der zweite Kostenblock
- **SOLLTE [SHOULD]** eine Qualitätseinstellung (Schatten, Größe des Licht-Pools, Antialiasing, Auflösungsdeckel) mit einem Automatikmodus anbieten, der die Qualität senkt, wenn die Frame-Zeit das Ziel überschreitet
- **MUSS [MUST]** das Modell parsen, ohne den Main-Thread länger als 200 Millisekunden am Stück zu blockieren — vorläufig —, damit der Ladezustand aus §B reaktionsfähig bleibt
- **MUSS [MUST]** innerhalb eines Modulgrößen-Budgets bleiben — vorläufig: 50 kB für das Einstiegsmodul und 350 kB für das Szenenmodul, jeweils komprimiert — und die gemessenen Größen festhalten (§L)

### J. Barrierefreiheit und Fallback

- **MUSS [MUST]** eine Repräsentation jeder Platzierung außerhalb des Canvas bereitstellen: eine Liste, gruppiert nach Etage und Bereich, mit Entitätsname, formatiertem Zustand und Actions — der Canvas-Inhalt ist für assistive Technologien nicht zugänglich
- **MUSS [MUST]** diese Liste über die Bedienelemente erreichbar machen, während die Szene gezeigt wird, und sie jederzeit im Accessibility-Tree führen
- **MUSS [MUST]** jede Action per Tastatur erreichbar machen, über diese Liste oder über Fokus-Traversierung der Platzierungen, mit sichtbarer Fokusanzeige
- **MUSS [MUST]** die Liste anstelle der Szene zeigen, wenn WebGL nicht verfügbar ist oder das Modell nicht lädt, sodass das Dashboard weiterhin Zustand meldet und Actions auslöst
- **DARF NICHT [MUST NOT]** Zustand allein über Farbe vermitteln; der Zustand eines Markers wird zusätzlich über Icon-Form, ein Badge oder Text getragen
- **MUSS [MUST]** `prefers-reduced-motion` für jede Animation beachten (§C, §F)
- **SOLLTE [SHOULD]** die Kamera per Tastatur bedienbar machen (Drehen, Zoom, Etage, Wandmodus)

### K. Sicherheit und Privatsphäre

- **MUSS [MUST]** dokumentieren, dass ein aus dem `www`-Verzeichnis ausgeliefertes Modell unter `/local/` **ohne Authentifizierung** für jeden erreichbar ist, der die URL kennt [R3], [R8], und dass ein Modell einer Wohnung deren Grundriss offenlegt — und, auf der Stufe `bound` aus `ha/lovelace-3d-home-model`, die Entitäts-Kennungen ihrer Sensoren, Kameras und Schlösser
- **SOLLTE [SHOULD]** einen authentifizierten Auslieferungspfad für das Modell empfehlen, wo das Deployment einen bietet; welcher Mechanismus das für eine reine Frontend-Card ist, ist eine offene Frage
- **DARF NICHT [MUST NOT]** zur Laufzeit Code oder Assets von einem Dritt-Origin laden — ein Wohnungs-Dashboard muss ohne Internetzugang funktionieren und darf seine Nutzung keinem CDN melden; alles, was die Card braucht, wird mit ihr ausgeliefert (§L)
- **MUSS [MUST]** Entitätsnamen, Zustände und Attributwerte als Text rendern, nie als Markup
- **MUSS [MUST]** die Modelldatei als nicht vertrauenswürdige Eingabe behandeln: Ein fehlerhaftes oder übergroßes Asset führt zum Fehlerzustand aus §B, nicht zu einem nicht reagierenden Dashboard
- **DARF NICHT [MUST NOT]** Zugangsdaten oder Tokens in die Konfiguration einbetten; URLs in der Konfiguration werden mit der Sitzung abgerufen, die das Frontend ohnehin hat

### L. Technologie-Stack

Der Stack ist vor allem nach einer Eigenschaft gewählt: Die Card muss sich wie ein Teil des Home-Assistant-Dashboards verhalten, nicht wie eine eingebettete Fremdanwendung. Sie verwendet deshalb, wo immer möglich, das wieder, worauf das HA-Frontend selbst gebaut ist, und beschränkt die 3D-spezifische Technik auf das Canvas.

| Schicht | Wahl | Warum sie zum HA-Dashboard passt |
| --- | --- | --- |
| Sprache | TypeScript, Strict-Modus | Das HA-Frontend ist in TypeScript geschrieben [R11] |
| Komponentenschicht | Lit 3 | Die Komponentenbibliothek des HA-Frontends selbst [R11]; die offiziellen Card- und Editor-Beispiele nutzen `LitElement` [R1] |
| Editor-Formulare | Das `ha-form`-Element und die Selektoren des Frontends, abgesichert | Der Editor sieht aus und verhält sich wie jeder native Card-Editor |
| Szenen-Renderer | three.js `WebGLRenderer` | MIT-lizenziert, ES-Modul-Build, glTF-Loader und Orbit-Kamera als hauseigene Addons [R12] |
| Modell-Laden | `GLTFLoader` (three.js-Addon) | Liest das glTF-2.0-Asset aus §B, einschließlich `EXT_meshopt_compression` [R13] |
| Kamera | `OrbitControls` (three.js-Addon) | Liefert die Polarwinkel- und Distanzgrenzen, die §C verlangt [R13] |
| Wand-Absenkung | Clipping-Planes der three.js-Materialien | Schneidet eine Wand und was an ihr hängt auf einer Höhe ab, ohne ihre Geometrie zu ändern [R12] |
| Marker und Labels | DOM-Elemente, über dem Canvas positioniert (`CSS2DRenderer`, three.js-Addon) | Echtes DOM: erbt HA-Theme-Variablen, HA-Icons, Fokus und Zeigerziele [R13] |
| Modell-Kompression | Meshopt | Der Decoder ist ein in sich geschlossenes Modul; keine separaten Decoder-Dateien [R13] |
| Theming | HA-Theme-CSS-Variablen | Dieselben Variablen, die jede Card konsumiert; folgt hellem und dunklem Modus [R14] |
| Build | Vite im Library-Modus: ein kleines Einstiegsmodul plus ein nachgeladenes Szenenmodul | Ressourcen werden einmal für das gesamte Frontend registriert, nicht pro Dashboard [R15] |
| Tests | Vitest für die Logik, die keine GPU braucht | — |

**Harmonie mit dem HA-Frontend**

- **MUSS [MUST]** in TypeScript mit aktiviertem `strict` geschrieben sein
- **MUSS [MUST]** das Card-Element, das Editor-Element und alle Bedienelemente auf dem Bildschirm mit Lit bauen — der Bibliothek, die das HA-Frontend selbst nutzt (belegt: `lit` 3.3.3 in der `package.json` des Frontends, 2026-12-25 [R11])
- **MUSS [MUST]** eine eigene Kopie von Lit bündeln und **DARF NICHT [MUST NOT]** ein JavaScript-Modul importieren oder eine Bibliotheks-Instanz oder ein Global verwenden, das das HA-Frontend zufällig lädt — der dokumentierte Kontrakt zwischen Frontend und Card ist das Custom Element mit seinen Properties [R1], nicht geteilte Module. Contexts brauchen kein geteiltes Modul: Sie werden per Schlüssel über das Event `context-request` angefordert [R1], die eigene Kopie von `@lit/context` der Card arbeitet also mit den Providern des Frontends zusammen
- **KANN [MAY]** Custom Elements, die das Frontend registriert hat — `ha-form`, dessen Selektoren, den Card-Container, das Icon-Element — per Tag-Namen verwenden. Keines davon ist eine dokumentierte API für die Verwendung in einem eigenen Editor oder einer eigenen Card (die Custom-Card-Seite dokumentiert das Formular-Schema nur über `getConfigForm` [R1]; `grep -i "ha-card\|ha-icon" custom-card.md` auf der Revision vom 2026-12-25 lieferte nichts), daher **MUSS [MUST]** jede Verwendung abgesichert sein: Die Card prüft, ob das Element definiert ist, wartet eine begrenzte Zeit darauf und rendert andernfalls ihren eigenen Fallback
- **SOLLTE [SHOULD]** jedes nicht-räumliche Editor-Feld (Modell-URL, Entität, Bindungen, Actions, Qualität) über `ha-form` mit den Selektoren des Frontends rendern, mit einfachen Lit-Eingabefeldern als abgesichertem Fallback; nur der 3D-Viewport und die Platzierungsliste sind bewusst eigene Editor-UI
- **MUSS [MUST]** Marker, Labels, Bedienelemente und die Nicht-Canvas-Liste aus §J als DOM-Elemente zeichnen und **DARF NICHT [MUST NOT]** Text oder Icons als Sprites oder Texturen in die WebGL-Szene zeichnen — DOM-Elemente beziehen Typografie und Farben aus dem HA-Theme, tragen Fokus und zugängliche Namen und erfüllen die Zeigerziel-Größen aus §G ohne zusätzliches Hit-Testing
- **MUSS [MUST]** jede Farbe, die nicht Teil des Modells ist, aus HA-Theme-CSS-Variablen beziehen — gesetzt pro Theme und pro Hell-/Dunkelmodus [R14] — sowohl in der DOM-Schicht als auch, über den berechneten Stil gelesen, für Szenenfarben wie Hintergrund, Zonen-Tönungen und Zustandsfarben
- **MUSS [MUST]** für eigene Icons den Material-Design-Icons-Satz verwenden, den das Frontend nutzt [R11], und für einen Marker das eigene Icon der Entität
- **DARF NICHT [MUST NOT]** HA-Frontend-Elemente außerhalb der eigenen Shadow-Root umstylen oder in sie hineingreifen

**Szenen-Rendering**

- **MUSS [MUST]** die Szene mit three.js über dessen `WebGLRenderer` rendern, der einen WebGL-2-Kontext anfordert [R12]
- **DARF NICHT [MUST NOT]** in dieser Revision der Spec den WebGPU-Renderer von three.js verwenden — er ist ein separater Build-Einstieg (`three/webgpu`) [R12], und ob die Webviews von Wand-Tablet-Apps WebGPU unterstützen, wurde nicht untersucht
- **MUSS [MUST]** three.js und seine Addons als ES-Module importieren (`three`, `three/addons/…`), damit der Bundler nur einschließt, was die Card nutzt [R12]
- **MUSS [MUST]** three.js auf eine exakte Version pinnen: Es veröffentlicht `0.x`-Releases (0.188.0 am 2026-12-25 [R12]), ein Versionsbereich gibt also kein Kompatibilitätsversprechen; Updates laufen über den Dependency-Bot und die Akzeptanzkriterien
- **MUSS [MUST]** das Modell mit `GLTFLoader` laden und die Kamera mit `OrbitControls` steuern und dessen Winkel- und Distanzgrenzen konfigurieren, um die Begrenzungen aus §C umzusetzen, statt eines von beiden neu zu implementieren
- **MUSS [MUST]** das Absenken der Wände mit Clipping-Planes auf den Materialien der Wand umsetzen (§C) [R12] und die Teilung von „Wände transparent" als zwei Zeichenvorgänge derselben Geometrie — einen deckenden, oberhalb der Sockelhöhe abgeschnitten, und einen durchscheinenden, unterhalb abgeschnitten und ohne Tiefenschreiben; das verdoppelt die Draw-Calls der Wände, solange der Modus aktiv ist, und zählt gegen das Budget aus §I
- **MUSS [MUST]** Marker und Labels mit `CSS2DRenderer` oder einer gleichwertigen Projektion des Ankers auf Bildschirmkoordinaten positionieren — das DOM-Element ist der Marker; die Szene hält nur seinen Anker
- **MUSS [MUST]** das bedarfsgesteuerte Rendern aus §F umsetzen, indem der Renderer aufgerufen wird, wenn sich etwas geändert hat, und **DARF NICHT [MUST NOT]** eine dauerhafte Animationsschleife installieren
- **MUSS [MUST]** die Wiederherstellung nach Kontextverlust aus §H über die Events `webglcontextlost` und `webglcontextrestored` des Canvas umsetzen

**Modell-Kompression**

- **MUSS [MUST]** Meshopt-komprimierte Modelle (`EXT_meshopt_compression`) unterstützen und den Meshopt-Decoder bündeln, den three.js als einzelnes Modul mit eingebettetem Decoder ausliefert [R13]; in einem Versuchslauf wurde er ohne eine einzige Netzwerkanfrage bereit [R22] — `ha/lovelace-3d-home-model` erlaubt einem Modell, diese Extension vorauszusetzen
- **DARF NICHT [MUST NOT]** in dieser Revision Draco-Geometriekompression oder KTX2/Basis-Texturkompression unterstützen — beide Loader rufen separate WebAssembly-Decoder-Dateien ab [R13], und `ha/lovelace-3d-home-model` verbietet beide in einem konformen Modell

**Build und Auslieferung**

- **MUSS [MUST]** zu einem kleinen **Einstiegsmodul** bauen — der einen URL, die als Dashboard-Ressource vom `type: module` registriert wird [R3] —, das das Card-Element definiert, es in `window.customCards` registriert, die Konfiguration validiert und keinen three.js-Code enthält
- **MUSS [MUST]** das **Szenenmodul** (three.js, Addons, Decoder, Szenenlogik) per dynamischem Import relativ zur eigenen URL des Einstiegsmoduls laden, wenn zum ersten Mal eine Card-Instanz verbunden wird. Dashboard-Ressourcen werden einmal für das Frontend konfiguriert, nicht pro Dashboard [R15]; ein einzelnes Bundle ließe jedes Dashboard für die Szenenbibliothek zahlen, auch jene, die die Card nie zeigen
- **MUSS [MUST]** das Einstiegsmodul, das Szenenmodul und das Editor-Modul als Dateien in einem Verzeichnis auf einem Origin ausliefern; kein Dritt-Origin (§K), keine separat gehostete Worker- oder WebAssembly-Datei
- **SOLLTE [SHOULD]** Vite im Library-Modus als Bundler verwenden; ein anderer Bundler ist zulässig, wenn seine Ausgabe die vorigen Anforderungen erfüllt. Belegt durch einen Versuchs-Build: Der Library-Modus mit dem Format `es` gab das Einstiegsmodul und das dynamisch importierte Szenenmodul als zwei Dateien aus, das Einstiegsmodul ohne three.js-Code [R22]
- **MUSS [MUST]** three.js und Lit als einzige Laufzeit-Abhängigkeiten neben dem eigenen Code der Card deklarieren und **MUSS [MUST]** jede weitere Laufzeit-Abhängigkeit in der Dokumentation der Card begründen — jede Abhängigkeit wird an ein Wand-Tablet ausgeliefert
- **MUSS [MUST]** Geometrie-Mathematik, Koordinatentransformationen und Konfigurationsvalidierung frei von DOM- und WebGL-Importen halten und mit Unit-Tests abdecken, die ohne GPU laufen
- **MUSS [MUST]** die komprimierte Größe jedes gebauten Moduls in der Dokumentation der Card festhalten und bei jedem three.js-Update neu messen — die Card selbst existiert nicht, das Budget in §I ist also ein Ziel. Die einzige Beobachtung ist eine Untergrenze aus dem Versuchs-Build einer leeren Hülle [R22]: 6,4 kB für das Einstiegsmodul (Lit, Element-Registrierung) und 180 kB für das Szenenmodul (Renderer, glTF-Loader, Orbit-Controls, Label-Renderer, Meshopt-Decoder), jeweils gzip-komprimiert, ohne jede Card-Logik

### M. Dashboard-Ergonomie

Eine Szene mit achtzig Markern ist ein Bild, kein Dashboard. Diese Regeln entscheiden, was wann gezeigt wird.

- **MUSS [MUST]** jede Platzierung einer **Ebene** zuordnen. Ohne explizites `layer` folgt die Ebene aus der Entitäts-Domain: `lighting` (light, switch), `climate` (climate, fan, humidifier und Sensoren der Device-Classes temperature und humidity), `security` (lock, alarm_control_panel, camera und Binärsensoren der Device-Classes door, window, opening, motion, smoke), `covers` (cover), `plants` (plant, valve, lawn_mower, Sensoren der Device-Class moisture und jede Platzierung auf einem `plant`- oder `bed`-Node) und `other`
- **MUSS [MUST]** einen Ebenen-Umschalter auf dem Bildschirm anbieten und die Konfiguration die Ebenen, ihre Namen, ihre Icons und ihre anfängliche Sichtbarkeit deklarieren lassen (§N `layers`)
- **MUSS [MUST]** erlauben, dass ein Kamera-Preset seine sichtbaren Ebenen angibt, sodass „Abendbeleuchtung" und „Sicherheits-Check" jeweils ein Tap sind
- **MUSS [MUST]** eine Platzierung in einem **Auffälligkeits**-Zustand zeigen, gleich welche Ebene sichtbar ist: standardmäßig `unavailable` und jeder Zustand, den die Platzierung unter `attention` aufführt (§N). Ein offen gelassenes Fenster ist auch in der Beleuchtungs-Ebene sichtbar
- **SOLLTE [SHOULD]** eine Auffälligkeits-Übersicht auf dem Bildschirm zeigen — eine Anzahl, die beim Antippen die betroffenen Platzierungen auflistet und die Kamera zu jeder bewegt
- **MUSS [MUST]** **Raum-Fokus** anbieten: Das Antippen der Bodenfläche eines Raums an einer Stelle, an der keine Platzierung getroffen wird, bewegt die Kamera so, dass sie diesen Raum einfasst, und senkt die Wände um ihn ab; ein zweiter Tap anderswo oder „Ansicht zurücksetzen" kehrt zurück. Eine `zone`-Platzierung **KANN [MAY]** diesen Tap stattdessen an eine Action binden (Navigation zur View dieses Raums)
- **MUSS [MUST]** `label`-Platzierungen lesbar halten: Ein Label zeigt den Wert, höchstens eine Zeile Name und nicht mehr als das Budget aus §I gleichzeitig; darüber hinaus klappen Labels zu Markern zusammen, bis die Kamera näher ist
- **SOLLTE [SHOULD]** die zwei vorgesehenen Kompositionen dokumentieren: als einzige Card einer Panel-View für ein Wand-Display und als vollbreite Card am Kopf einer Sections-View mit gewöhnlichen Cards für Details darunter
- **DARF NICHT [MUST NOT]** andere Cards in die Szene einbetten oder dort Entitäts-Steuerungen nachbauen — Details gehören in den More-Info-Dialog und in benachbarte Cards

### N. Konfigurationsschema

Die folgenden Schlüssel sind normativ. Ein hier nicht aufgeführter Schlüssel wird in `setConfig` abgelehnt. „Modell" in der Spalte Default bedeutet, dass der Wert aus den Metadaten des Modells stammt (§B).

**Oberste Ebene**

| Schlüssel | Typ | Pflicht | Default | Bedeutung |
| --- | --- | --- | --- | --- |
| `type` | String | ja | — | `custom:home-3d-view` |
| `schema_version` | Integer | ja | — | `1` für diese Spec |
| `model` | String (URL) | eines von `model`, `models` | — | Das zu ladende `.glb`, wenn es eine Datei ist |
| `models` | Map: Schlüssel → Modell-Eintrag | eines von `model`, `models` | — | Mehrere Dateien in einer Szene (§B) |
| `nodes` | Map: Node-Name → Node-Eintrag | nein | Modell | Liefert oder überschreibt Rollen und Bindungen |
| `placements` | Liste von Platzierungen | nein | nur implizite Platzierungen | Siehe unten |
| `views` | Map: Name → View-Preset | nein | berechnete Übersicht | Kamera-Presets |
| `initial_view` | String | nein | erstes aus `views` | Beim Laden gezeigtes Preset |
| `layers` | Map: Name → Ebenen-Eintrag | nein | eingebaute Ebenen aus §M | Ebenen-Deklarationen |
| `state_colors` | Map: Domain → (Zustand → Farbe) | nein | Theme-Defaults | Eine Farbe ist eine CSS-Farbe oder der Name einer Theme-Variable |
| `aspect_ratio` | String `w:h` | nein | `16:9` | Höhe in Masonry-Views und Stacks |
| `height` | `ratio` \| `fill` | nein | `ratio` | `fill` für Panel-Views (§H) |
| `rows` | Integer | nein | `8` | Höhe in der Sections-View (§H) |
| `gestures` | `auto` \| `always` \| `on_activate` | nein | `auto` | Scroll-Verhalten (§H); `auto` ist in einer Panel-View `always` |
| `controls` | Boolean | nein | `true` | Bedienelemente auf dem Bildschirm |
| `idle_reset` | Integer (Sekunden) | nein | aus | Rückkehr zur Startansicht im Leerlauf |
| `quality` | `auto` \| `low` \| `medium` \| `high` | nein | `auto` | §I |
| `max_model_size` | Zahl (MB) | nein | `25` | §B |

**Modell-Eintrag** (`models.<key>`)

| Schlüssel | Typ | Default | Bedeutung |
| --- | --- | --- | --- |
| `url` | String (URL) | — | Das zu ladende `.glb`; Pflicht |
| `position` | `[x, y, z]` (Meter) | aus dem Modell (§B) | Wo der Wurzel-Node der Datei in der Szene steht |
| `rotation_deg` | Zahl | aus dem Modell (§B) | Drehung um `+Y` |
| `visible` | Boolean | `true` | Ob die Datei anfangs gezeigt wird |

**Node-Eintrag** (`nodes.<name>`)

| Schlüssel | Typ | Bedeutung |
| --- | --- | --- |
| `role` | `floor` \| `room` \| `wall` \| `slab` \| `ceiling` \| `roof` \| `door` \| `window` \| `cover` \| `furn` \| `anchor` \| `plant` \| `bed` \| `stair` | Rolle des Nodes |
| `floor_id`, `area_id` | String | HA-Bindung |
| `level`, `height` | Zahl | Etagen-Reihenfolge und Wandhöhe |
| `exterior` | Boolean | Außenwand |
| `motion` | Objekt `{ type, axis, range, rest }` | Wie in `ha/lovelace-3d-home-model` §E |
| `name` | String | Anzeigename |

**View-Preset** (`views.<name>`)

| Schlüssel | Typ | Default | Bedeutung |
| --- | --- | --- | --- |
| `floor` | Node-Name | oberste Etage | Gewählte Etage |
| `walls` | `up` \| `cutaway` \| `half` \| `transparent` \| `down` | `cutaway` | Wandmodus |
| `azimuth`, `elevation` | Zahl (Grad) | `45`, `50` | Richtung, aus der die Kamera blickt |
| `distance` | Zahl (Meter) | passt zum Modell | Abstand zum Ziel |
| `target` | `[x, y, z]` (Meter, Bezugssystem `home`) | Modellmitte | Punkt, um den die Kamera kreist |
| `layers` | Liste von Ebenen-Namen | unverändert | In diesem Preset sichtbare Ebenen |

**Ebenen-Eintrag** (`layers.<name>`): `name` (String), `icon` (String), `visible` (Boolean, Default `true`), `domains` (Liste der Entitäts-Domains, die ihr standardmäßig zugeordnet sind).

**Platzierung**

| Schlüssel | Typ | Gilt für | Pflicht | Default | Bedeutung |
| --- | --- | --- | --- | --- | --- |
| `entity` | Entity-ID | alle | ja | — | Die gebundene Entität |
| `kind` | `marker` \| `label` \| `light` \| `object` \| `zone` | alle | ja | — | Repräsentation |
| `position` | `[x, y, z]` (Meter) | marker, label, light | ja, außer bei `anchor` | — | Anker im Bezugssystem von `relative_to` |
| `anchor` | Node-Name | marker, label, light | nein | — | Einen Modell-Anker statt `position` verwenden |
| `relative_to` | Node-Name | marker, label, light | nein | der `floor`-Node | Bezugssystem |
| `floor` | Node-Name | marker, label, light | bei mehreren Etagen ohne `relative_to` | die einzige Etage | Stockwerk |
| `node` | Node-Name | object, zone | ja | — | Ziel-Node (ein Raum bei `zone`) |
| `rotation` | `[x, y, z]` (Grad) | marker, label, light | nein | `[0, 0, 0]` | Orientierung |
| `scale` | Zahl | marker, label, light | nein | `1` | Größenfaktor |
| `layer` | Ebenen-Name | alle | nein | nach Domain (§M) | Ebene |
| `name` | String | marker, label | nein | formatierter Entitätsname | Anzeigename |
| `icon` | String | marker | nein | Icon der Entität | Icon |
| `attribute` | String | label | nein | — | Dieses Attribut statt des Zustands zeigen |
| `states` | Map: Zustand → `{ color, visible, emissive }` | alle | nein | `state_colors` | Erscheinung pro Zustand |
| `attention` | Liste von Zuständen | alle | nein | `[unavailable]` | Zustände, die durch jede Ebene sichtbar sind |
| `motion` | Objekt `{ type, axis, range, rest }` | object | nein | Modell | Ersetzt die Bewegung des Modells |
| `drive` | Objekt `{ attribute, min, max, invert }` | object | nein | Regel aus §D | Wie der Öffnungsgrad abgeleitet wird |
| `animate` | Boolean | object | nein | `false` | Daueranimation (§F) |
| `occlusion` | Boolean | marker, label | nein | `false` | Von Geometrie verdecken lassen |
| `size` | Objekt `{ min, max }` (CSS-Pixel) | marker, label | nein | `{ 24, 48 }` | Größenbereich auf dem Bildschirm |
| `tap_action`, `hold_action`, `double_tap_action` | Action | alle | nein | §G | Standard-HA-Actions |
| `hidden` | Boolean | alle | nein | `false` | Eine implizite Platzierung unterdrücken |

Ein Beispiel, das das Schema verwendet:

```yaml
type: custom:home-3d-view
schema_version: 1
model: /local/home/apartment.glb
height: fill
initial_view: overview
views:
  overview: { floor: floor_ground, walls: cutaway, azimuth: 45, elevation: 50 }
  security: { floor: floor_ground, walls: down, layers: [security] }
placements:
  - entity: sensor.living_room_temperature
    kind: label
    floor: floor_ground
    position: [3.20, 1.10, 2.45]        # metres, in the floor's frame
  - entity: light.kitchen_ceiling
    kind: light
    anchor: anchor_kitchen_ceiling      # a point the model provides
  - entity: cover.living_room_blind
    kind: object
    node: cover_living_room
    drive: { attribute: current_position, min: 0, max: 100 }
  - entity: binary_sensor.balcony_door_contact
    kind: marker
    relative_to: door_balcony           # rides with the door leaf
    position: [0.40, 1.90, 0.02]
    attention: ["on", unavailable]
    tap_action: { action: more-info }
```

## Akzeptanzkriterien

Diese Kriterien fassen mehrere Anforderungen zusammen; jede Anforderung oben bleibt für sich normativ.

- [ ] Das Artefakt ist eine Custom-Lovelace-Card, die im Card-Picker erscheint, aus ihrer Stub-Konfiguration rendert und weder Custom-Panel, Custom-View noch Integration braucht (§A)
- [ ] Die Dokumentation nennt die minimale HA-Version und wann die native Picture-Elements-Card die bessere Wahl ist (§A)
- [ ] Jede Abweichung von einer Geschwister-Spec steht in der Tabelle aus §A, und jede Geschwister-Spec trägt den Gegenverweis (§A)
- [ ] Jedes gültige `.glb` lädt; ein Modell ohne Metadaten rendert als reine Geometrie mit Rollen aus der Konfiguration (§B)
- [ ] Ein Modell, das sich gemäß `ha/lovelace-3d-home-model` selbst beschreibt, ist ohne Konfiguration pro Node nutzbar, jeder Metadaten-Schlüssel wird konsumiert, wie die Tabelle aus §B sagt, und die Konfiguration überschreibt das Modell (§B)
- [ ] Die Card funktioniert, wenn die Registry-Daten für Etagen, Bereiche, Entitäten oder Geräte weder aus den Contexts noch aus `hass` verfügbar sind (§B, §E)
- [ ] Laden, Scheitern und eine übergroße Datei haben jeweils einen sichtbaren Zustand; ein fehlender Node degradiert eine Bindung, nicht die Szene (§B)
- [ ] Zwei Card-Instanzen und der Editor teilen ein geparstes Modell, und ein View-Wechsel mit Rückkehr innerhalb der Karenzzeit lädt und parst nicht erneut (§B)
- [ ] Eine Wohnungs- und eine Gartendatei laden in eine Szene, platziert über die vom Garten angegebene Lage oder über die Konfiguration, mit zusammen gezeigten Etagen gleichen Levels und Nodes, die als `<Modell-Schlüssel>/<Node-Name>` adressierbar sind (§B, §C, §N)
- [ ] Ein Pflanzen- oder Beet-Node mit `entity_id` ergibt eine implizite Platzierung in der Ebene `plants` (§D, §M)
- [ ] Die Kamera kreist, zoomt und schwenkt innerhalb von Grenzen und dreht in Viertelumdrehungen (§C)
- [ ] Die Etagen-Umschaltung blendet die Stockwerke über der gewählten Etage samt ihrer Platzierungen aus (§C, §D)
- [ ] Die fünf Wandmodi existieren, der Schnitt folgt der Kamera, „Wände halb" senkt jede Wand der gewählten Etage auf die halbe Etagenhöhe ab, wobei Platzierungen oberhalb der Schnittkante sichtbar bleiben, „Wände transparent" zeigt jede Wand bis 0,50 m deckend und darüber durchscheinend, ohne Platzierungen zu verdecken oder zu blockieren, und Wände werden per Clipping abgesenkt, ohne ihre Türen und Fenster zu verzerren (§C)
- [ ] Kamera-Presets, die berechnete Übersicht und „Ansicht zurücksetzen" funktionieren wie konfiguriert (§C)
- [ ] Eine Platzierung lässt sich an einem beliebigen Punkt im Raum verankern — auf einer Oberfläche oder frei im Raum — ohne Raster- oder Slot-Beschränkung (§D)
- [ ] Eine Platzierung behält ihren physischen Ort, nachdem die Kamera sich bewegt hat und nach einem Neuexport mit unveränderten Node-Namen und Node-Bezugssystemen (§D)
- [ ] Eine an einem beweglichen Node verankerte Platzierung bewegt sich mit ihm (§D)
- [ ] Alle fünf Repräsentationsarten — marker, label, light, object, zone — sind verfügbar (§D)
- [ ] Ein Objekt bewegt sich um den aus Zustand oder Positions-Attribut abgeleiteten Öffnungsgrad, und die `motion` einer Platzierung ersetzt die des Modells (§D)
- [ ] Ein Modell-Node mit `entity_id` ergibt eine implizite Platzierung, die die Konfiguration ersetzen oder ausblenden kann (§D)
- [ ] Marker bleiben über Zoomstufen hinweg und hinter Geometrie lesbar und sichtbar (§D)
- [ ] Eine nicht unterstützte Schema-Version und ein unbekannter Schlüssel werden in `setConfig` mit einer Meldung abgelehnt (§D, §N)
- [ ] Der Editor enthält einen eigenen interaktiven Viewport, und eine Platzierung lässt sich anlegen, entlang von Oberflächen ziehen, von ihnen lösen, numerisch eintippen und per Tastatur justieren (§E)
- [ ] Die Massenplatzierung listet die unplatzierten Entitäten eines Bereichs und platziert die ausgewählten an passenden Ankern oder auf der Bodenfläche (§E)
- [ ] Der Editor listet implizite und defekte Platzierungen und lässt den Nutzer sie reparieren, überschreiben oder löschen (§E)
- [ ] Einrasten ist, sofern vorhanden, abschaltbar (§E)
- [ ] Die Ausgabe des Editors ist vollständiges, lesbares YAML, und eine handgeschriebene Konfiguration lädt (§E)
- [ ] Der Entitätszustand stammt aus dem `states`-Context, mit `hass` als Fallback; State-Updates berühren nur die betroffenen sichtbaren Platzierungen, werden zu einem Zeichenvorgang pro Display-Frame gebündelt, und es wird kein Frame gerendert, solange sich nichts ändert (§F)
- [ ] Werte und Namen stammen aus den Frontend-Formattern, mit dem `friendly_name`-Fallback (§F)
- [ ] `unavailable`, `unknown` und eine fehlende Entität haben jeweils eine eigene sichtbare Darstellung (§F)
- [ ] Das Schalten eines Lichts ändert eine Intensität und nie die Anzahl der Lichtquellen; Lichter jenseits des Pools leuchten, ohne zu beleuchten (§F)
- [ ] Das Tönen eines Raums oder Objekts färbt nie ein anderes um, das sein Material teilt (§F)
- [ ] Daueranimation ist standardmäßig aus, gedeckelt und stoppt, wenn die Card verborgen ist (§F)
- [ ] Tap-, Hold- und Double-Tap-Actions folgen der Standard-HA-Action-Konfiguration, und ein Kamera-Drag jenseits der Schwelle löst nie eine aus (§G)
- [ ] Schlösser, Alarmzentralen sowie Garagen-, Tor- und Tür-Covers öffnen beim Tap standardmäßig More-Info (§G)
- [ ] More-Info öffnet über das Event `hass-more-info` (§G)
- [ ] Zeigerziele sind in jeder Zoomstufe mindestens 24 mal 24 CSS-Pixel groß (§G)
- [ ] Die Card füllt mit `height: fill` eine Panel-View, liefert die Werte für `getGridOptions` und `getCardSize` aus §H und hat keine hart kodierte Pixelhöhe (§H)
- [ ] Außerhalb einer Panel-View scrollt das Dashboard über der Card, bis die Szene aktiviert ist (§H)
- [ ] Das Rendern stoppt, wenn die Card verborgen ist, der Rendering-Kontext wird beim Disconnect freigegeben, und ein verlorener oder verweigerter Kontext wird behandelt (§H)
- [ ] Die Bedienelemente sind in Telefonbreite bedienbar (§H)
- [ ] Die Ansicht folgt dem HA-Theme im hellen und dunklen Modus (§F, §H)
- [ ] Jede vorläufige Zahl aus §I ist durch einen gemessenen Wert für ein benanntes Referenzgerät ersetzt (§I)
- [ ] Der Editor warnt, wenn das Modell das Budget überschreitet, und die Pixel-Ratio ist gedeckelt (§I)
- [ ] Es werden nie mehr Marker und Labels gleichzeitig gezeigt, als das Budget erlaubt (§I, §M)
- [ ] Jede Platzierung ist ohne das Canvas, per Tastatur und bei nicht verfügbarem WebGL erreichbar und bedienbar; die Liste ist erreichbar, während die Szene gezeigt wird (§J)
- [ ] Zustand wird nie allein über Farbe vermittelt, und reduzierte Bewegung wird beachtet (§J)
- [ ] Die Dokumentation nennt, dass `/local/` unauthentifiziert ist und was ein Wohnungsmodell offenlegt (§K)
- [ ] Die Card lädt zur Laufzeit weder Code noch Assets von einem Dritt-Origin (§K)
- [ ] Die Card ist in striktem TypeScript geschrieben, und ihre Elemente, ihr Editor und ihre Bedienelemente sind Lit-Komponenten (§L)
- [ ] Lit und three.js sind gebündelt; die Card importiert kein Modul und nutzt kein Global des HA-Frontends (§L)
- [ ] Jedes per Tag-Namen verwendete Frontend-Element ist abgesichert und hat einen funktionierenden Fallback (§L)
- [ ] Marker, Labels und Bedienelemente sind DOM-Elemente, gestylt über HA-Theme-Variablen; kein Text oder Icon wird in die WebGL-Szene gezeichnet (§L)
- [ ] Die Szene nutzt three.js `WebGLRenderer`, `GLTFLoader`, `OrbitControls` und Clipping-Planes, mit three.js auf eine exakte Version gepinnt (§L)
- [ ] Meshopt-komprimierte Modelle laden; Draco und KTX2 werden nicht unterstützt (§L)
- [ ] Das Einstiegsmodul enthält keinen three.js-Code, und das Szenenmodul wird erst geladen, wenn eine Card-Instanz verbunden wird (§L)
- [ ] Alle Module werden aus einem Verzeichnis auf einem Origin ausgeliefert, und ihre komprimierten Größen sind festgehalten (§L)
- [ ] Geometrie- und Konfigurationslogik hat Unit-Tests, die ohne GPU laufen (§L)
- [ ] Jede Platzierung gehört zu einer Ebene; der Ebenen-Umschalter, Ebenen pro Preset und Auffälligkeits-Zustände, die durch ausgeblendete Ebenen sichtbar sind, funktionieren (§M)
- [ ] Das Antippen eines Raums fokussiert ihn, und Labels klappen jenseits des Budgets zu Markern zusammen (§M)
- [ ] Die Konfiguration akzeptiert genau die Schlüssel aus §N, mit den angegebenen Defaults (§N)
- [ ] Quality-Scale-Marker: nicht Teil der HA-Quality-Scale

## Referenzen

- Quellen abgerufen am 2026-12-25.
- [R1] Home Assistant Developer Docs — Custom card (`docs/frontend/custom-ui/custom-card.md`) (P): <https://developers.home-assistant.io/docs/frontend/custom-ui/custom-card/>
- [R2] Home Assistant Developer Docs — Frontend data (`docs/frontend/data.md`) (P): <https://developers.home-assistant.io/docs/frontend/data/>
- [R3] Home Assistant Developer Docs — Registering resources (`docs/frontend/custom-ui/registering-resources.md`) (P): <https://developers.home-assistant.io/docs/frontend/custom-ui/registering-resources/>
- [R4] Home Assistant — Picture elements card (`source/_dashboards/picture-elements.markdown`) (P): <https://www.home-assistant.io/dashboards/picture-elements/>
- [R5] Home Assistant — Actions (`source/dashboards/actions.markdown`) (P): <https://www.home-assistant.io/dashboards/actions/>
- [R6] Home Assistant — Panel view (`source/_dashboards/panel.markdown`) (P): <https://www.home-assistant.io/dashboards/panel/>
- [R7] Home Assistant — Floors (`source/_docs/organizing/floors.markdown`) (P): <https://www.home-assistant.io/docs/organizing/floors/>
- [R8] Home Assistant — HTTP integration, „Hosting files" (`source/_integrations/http.markdown`) (P): <https://www.home-assistant.io/integrations/http/>
- [R9] Khronos Group — glTF 2.0 Specification, „Coordinate System and Units" (P): <https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html>
- [R10] W3C — Web Content Accessibility Guidelines 2.2, SC 2.5.8 „Target Size (Minimum)" und SC 2.5.5 „Target Size (Enhanced)" (P): <https://www.w3.org/TR/WCAG22/>
- [R11] Home Assistant frontend — `package.json` (`lit`, `typescript`, `@mdi/js`) (P): <https://github.com/home-assistant/frontend/blob/dev/package.json>
- [R12] three.js — `package.json` (Version, Lizenz, Modul-Exports), `src/renderers/WebGLRenderer.js` (WebGL-2-Kontext, `localClippingEnabled`), `src/renderers/webgl/WebGLPrograms.js` (Lichtanzahlen in den Programm-Parametern), `src/materials/Material.js` (`clippingPlanes`) (P): <https://github.com/mrdoob/three.js>
- [R13] three.js — Addon-Quellen `examples/jsm/loaders/GLTFLoader.js`, `loaders/DRACOLoader.js`, `loaders/KTX2Loader.js`, `libs/meshopt_decoder.module.js`, `controls/OrbitControls.js`, `renderers/CSS2DRenderer.js` (P): <https://github.com/mrdoob/three.js/tree/dev/examples/jsm>
- [R14] Home Assistant — Frontend integration, „Defining themes" (`source/_integrations/frontend.markdown`) (P): <https://www.home-assistant.io/integrations/frontend/>
- [R15] Home Assistant — Multiple dashboards, „Adding YAML dashboards" (`source/dashboards/dashboards.markdown`; `resources` unter dem Top-Level-Schlüssel `lovelace:`) (P): <https://www.home-assistant.io/dashboards/dashboards/>
- [R16] Home Assistant frontend — Quelldateien `src/types.ts` (`entities`, `devices`, `areas`, `floors` auf `HomeAssistant`), `src/panels/lovelace/common/handle-action.ts` (`hass-more-info`), `src/data/context/index.ts` (Context-Schlüssel) (P): <https://github.com/home-assistant/frontend/tree/dev/src>
- [R17] Home Assistant core — `homeassistant/components/frontend/__init__.py` (das `www`-Verzeichnis ist als einfacher Static-Path `/local` registriert); Gegenprüfung zu [R3], [R8] (P): <https://github.com/home-assistant/core/blob/dev/homeassistant/components/frontend/__init__.py>
- [R18] Home Assistant frontend — `src/panels/lovelace/sections/hui-grid-section.ts` (12 Spalten, 56 px Zeilen, 8 px Gap), `src/state/more-info-mixin.ts` (Listener für `hass-more-info`), `src/panels/lovelace/ha-panel-lovelace.ts` (Ressourcen einmal pro Seite geladen), `src/panels/lovelace/editor/config-elements/hui-picture-elements-card-editor.ts` (interne Editor-Bridge); Gegenprüfung zu [R1], [R4], [R15], [R16] (P): <https://github.com/home-assistant/frontend/tree/dev/src>
- [R19] three.js — Dokumentationsseiten `WebGLRenderer`, `GLTFLoader`, `DRACOLoader`, `KTX2Loader`, `OrbitControls`, `CSS2DRenderer`; Migration Guide (WebGL 1 entfernt; Shader für die exakte Anzahl der Lichter erzeugt); npm-Registry-Eintrag `three` (0.188.0, MIT); Gegenprüfung zu [R12], [R13] (P): <https://threejs.org/docs/>, <https://github.com/mrdoob/three.js/wiki/Migration-Guide>
- [R20] Home Assistant Developer Docs — Cover-Entität (`current_cover_position`: 0 geschlossen, 100 offen; Device-Classes), Binärsensor-Entität (Device-Classes) (P); Developer-Blog „Format entity name helper", 2026-05-11 („As of Home Assistant 2026.4") (P); Home-Assistant-Blog „Naming things in Home Assistant", 2026-11-03 („The friendly name is on its way out") (P): <https://developers.home-assistant.io/docs/core/entity/cover/>, <https://developers.home-assistant.io/blog/2026/05/11/format-entity-name-helper>, <https://www.home-assistant.io/blog/2026/11/03/naming-things-in-home-assistant/>
- [R21] Vite — Build-Guide, „Library Mode" (P): <https://vite.dev/guide/build>; W3C — Understanding SC 2.5.8, Gegenprüfung zu [R10] (P): <https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html>; WebGL-Kontextlimits — Chromium `content/renderer/webgraphicscontext3d_provider_impl.cc` (16, Android 8, Worker 4), WebKit `Source/WebCore/html/canvas/WebGLRenderingContextBase.cpp` (16, Worker 4) (P): <https://github.com/chromium/chromium/blob/main/content/renderer/webgraphicscontext3d_provider_impl.cc>, <https://github.com/WebKit/WebKit/blob/main/Source/WebCore/html/canvas/WebGLRenderingContextBase.cpp>
- [R22] Versuchsläufe für diese Spec, 2026-12-25, Node 22, three.js 0.188.0, Vite 8.4.6, Lit 3.3.3 — nicht im Repository abgelegt: (a) `GLTFLoader.parse` eines handgebauten Assets: `extras` landen in `userData`, der originale Node-Name in `userData.name`, `Wall 1` lädt als `Wall_1`, ein wiederholter Name erhält `_1`; (b) `MeshoptDecoder.ready` wurde mit null `fetch`-Aufrufen erfüllt, und das Decoder-Modul enthält weder URL- noch Fetch-Bezug; (c) ein Vite-Library-Build eines Lit-Elements, das ein three.js-Szenenmodul dynamisch importiert
- `ha/lovelace-3d-home-model`
- `ha/lovelace-3d-home-model-generation`
- `ha/lovelace-card-patterns`
- `ha/lovelace-card-editor`
- `ha/lovelace-card-entity-selector`
- `ha/card-panel-sizing`
- `ha/frontend-data-api`
- `ha/lovelace-views-panels`
- `ha/lovelace-layout-antipatterns`
- `ha/upstream-docs-verification`

## Offene Fragen

- **Quelltext-belegtes Frontend-Verhalten**: Die Registry-Felder auf `hass`, das Event `hass-more-info` und die String-Schlüssel der Registry-Contexts wurden aus dem Frontend-Quelltext gelesen, nicht aus der Dokumentation; nur der Schlüssel `states` ist dokumentiert [R1]. Sie können sich ohne Ankündigung ändern. Die Card hat für das erste und dritte einen Fallback und verifiziert das zweite erneut.
- **`friendly_name`-Fallback**: Der Home-Assistant-Blog hat am 2026-11-03 den Plan angekündigt, den Friendly Name abzukündigen und schließlich zu entfernen, mit Vorankündigung vor einer Entfernung [R20]. §F nutzt das Attribut nur als Fallback für Frontends ohne `formatEntityName`; der Fallback muss entfallen, sobald die minimale HA-Version ihn überflüssig macht.
- **Frontend-Elemente als API**: §L erlaubt `ha-form`, die Selektoren, den Card-Container und das Icon-Element nur hinter einer Absicherung, weil keines für diese Verwendung dokumentiert ist. Offen, bis der Frontend-Quelltext auf ihr Ladeverhalten gelesen ist; die Antwort entscheidet, wie oft der Fallback tatsächlich gezeigt wird.
- **Kanal von der Vorschau zum Editor**: §E verlangt, dass der Editor einen eigenen Viewport trägt, weil das native Vorschau-Ziehen über eine interne Bridge läuft [R18]. Öffnet das Frontend diese Bridge für Custom-Cards, könnte der Editor auf seinen zweiten Viewport verzichten.
- **Füllhöhe in einer Panel-View**: §H verlangt `height: fill`. Wie eine Card die Höhe erfährt, die unterhalb des Dashboard-Headers bleibt — eine CSS-Variable, eine Container-Query oder Messung —, wurde nicht untersucht.
- **WebGPU**: §L schließt den WebGPU-Renderer von three.js aus. Offen, weil die WebGPU-Unterstützung in den Webviews der gängigen Wand-Tablet-Apps nicht untersucht wurde.
- **Authentifizierte Modell-Auslieferung**: `/local/` ist unauthentifiziert. Welcher Pfad einer reinen Frontend-Card eine authentifizierte Asset-URL gibt — ein von einer Integration registrierter Static-Path, die Media-Source oder etwas anderes —, wurde nicht untersucht.
- **Gemessene Budgets**: Jede Zahl in §I sowie die Pool-, Schwellen- und Bildraten-Defaults an anderer Stelle sind vorläufig. Sie bleiben offen, bis eine Implementierung auf einem benannten Referenzgerät gemessen ist.
- **Folge-Spec für gebaute Cards**: §A deklariert TypeScript, Lit und einen Bundler als Ausnahmen für diese Card. `ha/lovelace-card-patterns` kündigt eine Folge-Spec für genau diese an; ob §L zu deren Keim wird, ist unentschieden.
- **Anleitung zur Modell-Erstellung**: Aufbau und Benennung des Modells sind in `ha/lovelace-3d-home-model` definiert. Offen bleibt, wie ein bestimmtes Modellierwerkzeug eine solche Datei erzeugt; diese Frage wird dort geführt.
- **Skalierung der Platzierungs-Ablage**: Platzierungen leben in der Card-Konfiguration. Ob eine Wohnung mit mehreren hundert Platzierungen im Dashboard-YAML handhabbar bleibt oder eine eigene Ablage braucht, ist ohne realen Korpus unbekannt; implizite Platzierungen aus dem Modell senken die Zahl, beantworten die Frage aber nicht.
- **Pflanzenwachstum und Jahreszeiten**: Eine Pflanze wird in ihrer modellierten Größe gezeigt. Eine Bindung ihrer Größe oder ihres Aussehens an eine Wachstumsphase oder Jahreszeit ist nicht spezifiziert; die Frage wird in `ha/lovelace-3d-home-model` geführt.
- **Skill-Schicht**: Ob diese Spec von einem neuen Skill oder von einer Erweiterung des bestehenden Lovelace-Card-Scaffoldings konsumiert wird, ist unentschieden.
