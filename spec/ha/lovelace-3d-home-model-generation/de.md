# HA-Dashboard: Erzeugung des 3D-Wohnungsmodells (Interview, Generator, Prüfer)

Status: draft

## Kontext

`ha/lovelace-3d-home-model` definiert, wie eine Modelldatei für die 3D-Wohnungsansicht aussehen muss. Wie ein Nutzer zu einer kommt, sagt sie nicht. Eine Wohnung in einem 3D-Werkzeug zu modellieren und mit den richtigen Node-Namen und Metadaten zu exportieren, ist Arbeit, die nur wenige Home-Assistant-Nutzer leisten werden; ohne einen praktikablen Weg zu einer konformen Datei hat die Ansicht nichts zu zeigen.

Diese Spec definiert diesen Weg: einen **Skill**, der den Nutzer zu seiner Wohnung und seinem Garten befragt, die Antworten in einer einfachen **Beschreibungsdatei** (`ha/lovelace-3d-home-description`) festhält und einen deterministischen **Generator** daraus konforme `.glb`-Dateien erzeugen lässt — eine für die Wohnung, eine für den Garten —, die ein **Prüfer** verifiziert, bevor sie übergeben werden. Die Beschreibung, nicht das Gespräch, ist die Quelle der Wahrheit: Der Nutzer kann sie lesen, eine Zahl korrigieren und neu erzeugen.

Pflanzen gehören bewusst dazu. Ein Nutzer, der Pflanzen in Home Assistant verwaltet — mit dem eingebauten Plant-Monitor oder mit einer Pflanzenverwaltungs-Integration wie Kamerplanter —, will jede Pflanze dort sehen, wo sie steht, samt ihrem Zustand. In der Integration von Kamerplanter sind eine Pflanze und ein Standort je ein Gerät mit mehreren Sensor-Entitäten (beobachtet in `kamerplanter-ha`, `custom_components/kamerplanter/sensor.py`: `PlantPhaseSensor`, `PlantDaysUntilWateringSensor`, `LocationActivePlantCountSensor`, gelesen am 2026-12-25); das Modell bindet eine Entität pro Pflanze und pro Beet, und die Card erreicht den Rest über das Gerät dieser Entität.

Herkunft der Inhalte: Das Zielformat ist `ha/lovelace-3d-home-model`. Dass sich ein `.glb` ohne 3D-Bibliothek schreiben lässt, wurde am 2026-12-25 durch einen Versuch belegt: Ein 40-Zeilen-Python-Skript, das nur `json` und `struct` nutzt, schrieb ein Ein-Quader-Modell mit den verlangten Metadaten; three.js 0.188.0 lud es mit intakten Node-Namen und `extras`, und der Khronos-glTF-Validator (npm-Paket `gltf-validator`, 2.0.0-dev.3.10) meldete keine Fehler, Warnungen oder Hinweise (`[R3]`). Die Home-Assistant-Fakten — die Domain `plant`, Ventil- und Cover-Positionen, der unauthentifizierte `/local/`-Pfad — wurden aus der offiziellen Doku gelesen (`[R4]`–`[R6]`). Das Interview und die geometrischen Vereinfachungen sind **Design-Entscheidungen dieser Spec**; Generator und Prüfer existieren in `scripts/home3d/` und werden von `tests/home3d/` auf zwei ausgedachten Beispielen ausgeführt — einem Haus mit zwei Etagen und einem Garten —, deren Modelle den Prüfer und den Khronos-glTF-Validator bestehen (Lauf vom 2026-12-25). Eine echte Wohnung lief am 2026-12-26: eine Dachgeschosswohnung mit sieben Räumen und Balkon, zuerst über das Interview, dann aus einem gescannten Bauplan, den der Nutzer lieferte (eine PDF-Seite, Maßstab 1:100). Das Interview legte die Räume mehrfach falsch; der Plan klärte den Grundriss, seine Beschreibung validierte, und sein Modell bestand den Prüfer und den Khronos-glTF-Validator. Gelesen hat den Plan das Modell des Skills, kein Skript. Das ist ein Lauf an einem Plan: Wie zuverlässig andere Pläne gelesen werden, ist nicht festgestellt, und kein Garten, keine Treppe und keine zweite Etage einer echten Wohnung lief.

Abgrenzung: Das Format der Beschreibung gehört `ha/lovelace-3d-home-description`; der Aufbau der Ausgabedatei gehört `ha/lovelace-3d-home-model`; wie die Card sie zeigt, `ha/lovelace-3d-home-view`. Die allgemeine Interview-Methode für Anforderungen gehört der Requirements-Elicitation-Spec des Portfolios; diese Spec legt nur fest, was ein Wohnungs-Interview fragen und festhalten muss. Regeln zum Verfassen von Skills (Frontmatter, Layout, Review) gehören der Skill-Management-Spec des Portfolios.

Leser: der Autor des Skills und seiner Skripte, Reviewer, die sie an den Akzeptanzkriterien messen, und Autoren anderer Erzeuger, die dasselbe Beschreibungsformat schreiben wollen.

Quality-Scale-Marker: Die Modellerzeugung ist **nicht Teil der HA-Quality-Scale**.

## Ziele

- Einem Nutzer ohne 3D-Modellierkenntnisse aus einem Gespräch ein konformes Modell seiner Wohnung und seines Gartens verschaffen
- Die Antworten des Nutzers in einer lesbaren Beschreibungsdatei halten, die das Gespräch überdauert und das Modell exakt neu erzeugt
- Dateien erzeugen, die keine Nacharbeit brauchen: standardmäßig `structured`, `bound`, wenn der Nutzer Kennungen liefert
- Pflanzen, Beete und Bewässerungspunkte als eigene Elemente zeigen, bindbar an die Entitäten, die sie beschreiben
- Einem Nutzer, der einen Grundriss hat, ermöglichen, ihn zu übergeben und daraus das Modell zu bekommen, mit Fragen nur zu dem, was der Plan nicht zeigt
- Nie eine Schätzung als Messung ausgeben: Jedes angenommene Maß ist markiert, in der Beschreibung und im Bericht
- Die Ausgabe belegen: Jede Datei wird gegen die Modell-Spec geprüft, und was nicht geprüft wurde, wird gesagt

## Nicht-Ziele

- Ein allgemeines 3D-Modellierwerkzeug oder ein Grundriss-Editor
- Import von Grundrissen aus CAD- oder BIM-Dateien und das Lesen eines Plans per Bildverarbeitung — einen Plan, den der Nutzer als Bild oder PDF liefert, liest der Skill selbst (§H)
- Fotorealismus: Texturen, detaillierte Möbel, botanische Genauigkeit
- Gekrümmte Wände, geneigtes Gelände und Split-Level — außerhalb des ersten Beschreibungsformats
- Direktes Lesen der Home-Assistant-Instanz des Nutzers — der Skill arbeitet mit dem, was der Nutzer liefert
- Das Schreiben des Dashboards — der Skill übergibt ein Konfigurations-Snippet und endet dort
- Die Card selbst und ihr Editor

## Anforderungen

### A. Artefakte eines Laufs

- **MUSS [MUST]** pro angeforderter Modellart eine **Beschreibungsdatei** (`<name>.dwelling.json`, `<name>.garden.json`) und das daraus erzeugte `.glb` erzeugen — den Garten stets als eigenes Paar, nie in die Wohnung gemischt (`ha/lovelace-3d-home-model` §J)
- **MUSS [MUST]** pro `.glb` einen **Prüfbericht** (§E) und pro Etage eine **Planzeichnung** (§C) als SVG erzeugen
- **MUSS [MUST]** ein Konfigurations-Snippet für die Card aus `ha/lovelace-3d-home-view` erzeugen, das die erzeugten Dateien referenziert — `model` für eine Datei, `models` für eine Wohnung mit ihrem Garten
- **MUSS [MUST]** alle Artefakte in ein Verzeichnis schreiben, das der Nutzer nennt, und **DARF NICHT [MUST NOT]** in ein Home-Assistant-Konfigurationsverzeichnis schreiben, sofern der Nutzer es nicht nennt
- **MUSS [MUST]** die Beschreibung als Quelle der Wahrheit behandeln: Das `.glb` wird nie von Hand oder vom Skill bearbeitet, es wird neu erzeugt
- **MUSS [MUST]** deterministisch erzeugen: Dieselbe Beschreibung und dieselbe Generator-Version ergeben ein byte-identisches `.glb`, sodass ein erneuter Lauf die Datei nur dort ändert, wo sich die Beschreibung geändert hat

### B. Beschreibung

Das Beschreibungsformat gehört `ha/lovelace-3d-home-description`; diese Spec sagt nur, wie der Skill und seine Skripte es verwenden.

- **MUSS [MUST]** Beschreibungen in genau diesem Format schreiben und lesen; das Interview schreibt nichts, was das Format nicht definiert, und der Generator liest nichts anderes
- **MUSS [MUST]** jede Beschreibung vor dem Erzeugen gegen das Schema jener Spec und ihre Regeln jenseits des Schemas validieren und eine ungültige mit Sammlung, Schlüssel und Feld jedes Verstoßes ablehnen
- **MUSS [MUST]** jeden `key` beibehalten, sobald ein `.glb` übergeben wurde, sodass Node-Namen — und mit ihnen die Platzierungen der Card — die Neuerzeugung überstehen
- **MUSS [MUST]** unter `assumed` jeden Wert festhalten, den der Nutzer nicht gemessen hat, wie jene Spec es definiert

### C. Interview

- **MUSS [MUST]** die Beschreibung über ein Interview in der Sprache des Nutzers erfassen — für Räume und Öffnungen alternativ aus einem Grundriss, den der Nutzer liefert (§H) —, eine Frage nach der anderen, und die Beschreibungsdatei nach jedem bestätigten Schritt schreiben, sodass ein unterbrochenes Interview aus der Datei heraus fortgesetzt wird
- **MUSS [MUST]** damit beginnen, den Umfang zu klären — Wohnung, Garten oder beides, und welche Etagen —, und **MUSS [MUST]** anbieten, mit einer Etage oder einem Teil zu beginnen und später zu erweitern
- **MUSS [MUST]** in dieser Reihenfolge fragen und überspringen, was nicht zutrifft: Bezugspunkt und Himmelsrichtung; Etagen; pro Etage die Räume mit Form, lichten Maßen und wie sie aneinandergrenzen; Höhen; pro Raum die Türen, Fenster und deren Behänge; Treppen; feste Möbel, nur wenn der Nutzer sie will; Beete und Pflanzen; Anker für Lampen, Sensoren und Bewässerung; Home-Assistant-Kennungen
- **MUSS [MUST]** für einen Garten in dieser Reihenfolge fragen: Grundstücksumriss und Bezugsecke; wo die Wohnung darauf steht; die Zonen und ihre Oberflächen; Zäune, Hecken, Mauern und Tore; Beete, Töpfe und Pflanzen; Wasserauslässe und Sensorpositionen; Nebengebäude
- **MUSS [MUST]** Nachbarschaft in den Worten des Nutzers erfragen („die Küche liegt östlich vom Wohnzimmer und teilt dessen Wand") und Koordinaten selbst berechnen; der Nutzer wird nie nach Koordinaten gefragt
- **MUSS [MUST]** „weiß ich nicht" und „ungefähr" akzeptieren: Der Wert wird den Standardmaßen oder der Schätzung des Nutzers entnommen und unter `assumed` festgehalten; der Skill **DARF NICHT [MUST NOT]** ein Maß stillschweigend erfinden und **DARF NICHT [MUST NOT]** einen angenommenen Wert als gemessen ausgeben
- **MUSS [MUST]** nach jeder Etage und jedem Garten die **Planzeichnung** zeigen: ein aus der Beschreibung erzeugtes SVG in Draufsicht, mit Raumnamen, lichten Maßen, Flächen und Öffnungen, angenommene Werte sichtbar markiert. Der Nutzer bestätigt die Zeichnung oder korrigiert sie, bevor ein `.glb` erzeugt wird
- **MUSS [MUST]** benennen, was nicht aufgeht — Räume, die sich überlappen, ein Abstand zwischen Räumen, den keine Wand erklärt, eine Etage, deren Räume die genannten Außenmaße nicht füllen, eine Öffnung, die breiter ist als ihre Wand —, und es mit dem Nutzer klären, statt Zahlen eigenmächtig anzupassen
- **MUSS [MUST]** Pflanzen so erfragen, dass es zu einem Pflanzenverwaltungs-Nutzer passt: pro Pflanze oder pro einheitlicher Gruppe den Standort (Raum, Beet oder Topf), eine Form aus dem Katalog und grob Höhe und Breite; ein Artname ist optional und nie Pflicht
- **MUSS [MUST]** Home-Assistant-Kennungen zuletzt und als optional erfragen, nachdem gesagt wurde, dass ein Modell mit Kennungen offenlegt, welche Entitäten existieren und wo, und dass eine Datei im `www`-Verzeichnis von Home Assistant unter `/local/` ohne Authentifizierung ausgeliefert wird [R6]
- **DARF NICHT [MUST NOT]** eine Kennung raten. Eine `area_id`, `floor_id` oder `entity_id` gelangt nur in die Beschreibung, wenn der Nutzer sie genannt hat oder sie aus Material gelesen wurde, das der Nutzer dafür bereitgestellt hat
- **SOLLTE [SHOULD]**, wo der Nutzer Pflanzen in Home Assistant verwaltet, anbieten, jede Pflanze und jedes Beet an die eine Entität zu binden, die dafür steht

### D. Generator

- **MUSS [MUST]** ein mit dem Skill ausgeliefertes Skript sein, das eine Beschreibung liest und ein `.glb` schreibt, ohne Netzwerkzugriff und ohne interaktive Eingabe; das Gespräch schreibt nie Geometrie
- **MUSS [MUST]** von nichts außer der Standardbibliothek seiner Laufzeit abhängen — ein `.glb` ist ein JSON-Chunk plus ein Binärpuffer, und es zu schreiben braucht keine 3D-Bibliothek [R3]
- **MUSS [MUST]** Dateien schreiben, die `ha/lovelace-3d-home-model` auf der Stufe `structured` erfüllen, oder `bound`, wenn jede Etage `floor_id` und jeder Raum `area_id` trägt, und genau diese Stufe beanspruchen
- **MUSS [MUST]** jedes Wandsegment als geschlossenen Körper bauen, zusammengesetzt aus Quadern um seine Öffnungen — die Wand neben einer Öffnung, der Sturz darüber, die Brüstung unter einem Fenster —, sodass Öffnungen ohne boolesche Geometrie-Operationen ausgespart werden
- **MUSS [MUST]** Wände an jeder Ecke und jedem Anschluss teilen, Ursprung und lokales `X` jeder Wand so setzen, wie die Modell-Spec es verlangt, und jede Tür, jedes Fenster, jedes Tor und jeden Behang unter seine Wand hängen, mit einem vollständigen `motion`-Objekt, abgeleitet aus `operation`, `hinge` und `opens_into`
- **MUSS [MUST]** einen `slab` pro Raum ausgeben, ein `ceiling` pro Wohnungsraum außer bei `ceiling: false`, ein `cover` für jede Öffnung, die einen hat, und Anker ohne Geometrie
- **MUSS [MUST]** Möbel, Beete und Pflanzen aus einem festen Katalog stilisierter Low-Polygon-Formen bauen, skaliert auf die angegebene Größe: eine Form für jeden Möbeltyp aus `ha/lovelace-3d-home-description` §G und für jede Pflanzenform und jeden Beet-Typ aus `ha/lovelace-3d-home-model` §E
- **MUSS [MUST]** eine Pflanze mit `count` größer eins als einen Node ausgeben, der so viele Kopien in der Reihe enthält, die `ha/lovelace-3d-home-description` §H definiert, und Pflanzen gleicher Form und Größe ein Mesh teilen lassen
- **MUSS [MUST]** untexturierte Materialien mit flächigen Farben verwenden — eines pro Oberflächenart —, sodass eine erzeugte Datei keine Bilder trägt
- **MUSS [MUST]** `kind`, `origin`, `north_offset_deg`, die Konformitätsstufe und, bei einem Garten, `dwelling` in `asset.extras.ha_home` schreiben
- **MUSS [MUST]** für jede geschriebene Datei die sechs Budget-Größen aus `ha/lovelace-3d-home-model` §H berichten
- **KANN [MAY]** die Datei unkomprimiert lassen; die Modell-Spec verlangt keine Kompression

### E. Prüfer

- **MUSS [MUST]** ein mit dem Skill ausgeliefertes Skript sein, das ein `.glb` liest und Regel für Regel berichtet, ob es `ha/lovelace-3d-home-model` erfüllt: jede Regel, die ein Programm aus dem JSON-Chunk entscheiden kann, als bestanden oder nicht bestanden, jede andere Regel als **ungeprüft** mit Begründung
- **MUSS [MUST]** mindestens prüfen: Container und Szene, Wurzel-Node und `kind`, die Extension-Allowlist, die Hierarchie, Namensmuster und Eindeutigkeit, Rollen-Metadaten und ihre Pflichtschlüssel, Vollständigkeit von `motion`, Transformationen von Wurzel-, Etagen- und Raum-Nodes, das Fehlen von Kennungen in einem als teilbar beanspruchten Modell, die beanspruchte Konformitätsstufe und die Budget-Größen
- **MUSS [MUST]** den Khronos-glTF-Validator [R2] ausführen, wenn er auf der Maschine verfügbar ist, und sein Ergebnis aufnehmen; ist er es nicht, sagt der Bericht, dass der Validator **nicht ausgeführt** wurde — nie, dass die Datei ihn bestanden hat
- **MUSS [MUST]** mit einem Fehlerstatus enden, wenn eine geprüfte Regel nicht bestanden ist, sodass der Skill und ein CI-Job sich darauf verlassen können
- **MUSS [MUST]** auf jedem `.glb` arbeiten, nicht nur auf erzeugten, sodass eine handmodellierte Datei mit demselben Werkzeug geprüft werden kann
- **MUSS [MUST]** die geprüfte Datei als nicht vertrauenswürdig behandeln: Ein aus ihr übernommener Name oder eine Meldung gelangt als eine druckbare Zeile begrenzter Länge in den Bericht, sodass die Datei keine eigenen Überschriften oder Absätze in den Bericht setzen kann, und der Validator wird **nie** aus dem Arbeitsverzeichnis geladen, sodass das Prüfen einer Datei in einem fremden Ordner nicht dessen Code ausführt
- **MUSS [MUST]** vom Skill auf jeder erzeugten Datei ausgeführt werden; eine Datei, deren Prüfung fehlschlug, wird nicht als konform übergeben, und der Bericht begleitet die Datei immer

### F. Übergabe

- **MUSS [MUST]** dem Nutzer in seiner Sprache sagen, was wo erzeugt wurde, welche Konformitätsstufe jede Datei erreicht hat, welche Regeln ungeprüft sind und welche Maße angenommen sind
- **MUSS [MUST]** erklären, wie die Dateien Home Assistant zugänglich gemacht werden, und die `/local/`-Warnung wiederholen, wenn eine Datei Kennungen trägt
- **MUSS [MUST]** klar sagen, wenn dem Nutzer keine Card zur Verfügung steht, die das Modell anzeigt, statt nahezulegen, das Modell sei sofort nutzbar
- **MUSS [MUST]** erklären, wie das Modell später geändert wird: die Beschreibung bearbeiten oder das Interview fortsetzen, dann neu erzeugen — die Schlüssel bleiben, also bleiben Platzierungen in der Card gültig
- **SOLLTE [SHOULD]** einen Weg anbieten, das Ergebnis ohne Home Assistant anzusehen; welcher Viewer das ist, ist eine offene Frage

### G. Form des Skills

- **MUSS [MUST]** als Skill ausgeliefert werden, nicht als Agent: Das Interview ist ein Dialog mit einer Bestätigung nach jedem Schritt, und das Ergebnis ist ein Satz Dateien auf der Platte
- **MUSS [MUST]** allein aus der Beschreibungsdatei heraus fortsetzbar sein, ohne Zustand aus einem früheren Gespräch
- **MUSS [MUST]** Generator und Prüfer ohne den Skill von einer Kommandozeile aus nutzbar halten, sodass ein Nutzer oder ein CI-Job nach dem Bearbeiten einer Beschreibung von Hand neu erzeugen und prüfen kann
- **MUSS [MUST]** das JSON Schema aus `ha/lovelace-3d-home-description` ausliefern und jede Beschreibung vor dem Erzeugen dagegen validieren
- **MUSS [MUST]** Tests mitbringen, die Generator und Prüfer auf Beispiel-Beschreibungen ausführen — mindestens eine Wohnung mit zwei Etagen, einen Garten mit Wohnungs-Lage und eine Beschreibung, die abgelehnt werden muss

### H. Start von einem Grundriss

Wer einen Grundriss hat — einen Scan, ein Foto, ein PDF —, muss nicht nach dem gefragt werden, was darauf gedruckt steht. Das Lesen des Plans ersetzt die Fragen aus §C zu Räumen und Öffnungen; jede andere Regel aus §C gilt weiter.

- **MUSS [MUST]** einen Grundriss, den der Nutzer als Bild oder PDF liefert, als Ausgangsmaterial annehmen, und **MUSS [MUST]** diesen Weg beim Klären des Umfangs anbieten
- **MUSS [MUST]** den Plan selbst lesen: Der Skill sieht sich das Blatt an. Kein Skript, keine Bildverarbeitungs-Abhängigkeit und kein Netzwerkdienst ist beteiligt, und der Plan **DARF NICHT [MUST NOT]** irgendwohin gesendet werden
- **MUSS [MUST]**, wo das Blatt mehr als eine Wohnung oder Etage zeigt, klären, welche gemeint ist — aus einer Markierung auf dem Blatt oder durch Nachfragen —, bevor Maße gelesen werden
- **MUSS [MUST]** aus dem Plan in einem Durchgang entwerfen: die Räume mit ihren Umrissen, die Wanddicken als Abstände zwischen ihnen, Türen, Fenster und einen Balkon oder eine Terrasse, geschrieben in die Beschreibung im Format aus §B
- **MUSS [MUST]** ein auf dem Plan gedrucktes Maß als gemessen nehmen und jeden Wert, der der Zeichnung per Maßstab entnommen ist — eine Lage, eine Tiefe ohne gedruckte Zahl —, unter `assumed` als `estimate` führen
- **MUSS [MUST]** den Entwurf gegen die Zahlen des Plans selbst prüfen, bevor er gezeigt wird: Wo eine gedruckte Raumfläche und die Fläche des entworfenen Umrisses um mehr als 5 % abweichen oder gedruckte Maße keine gerade durchlaufende Wand ergeben, wird die Abweichung dem Nutzer genannt
- **MUSS [MUST]** die Händigkeit des Plans erhalten: Der Entwurf darf gegenüber dem Blatt gedreht sein, nie gespiegelt, und der Skill sagt, wie er gedreht ist
- **MUSS [MUST]** die Planzeichnung aus §C zeigen und bestätigen lassen: Die Schritte `rooms` und `openings` bleiben `open`, und die Etage bleibt aus `plans_confirmed` heraus, bis der Nutzer bestätigt
- **MUSS [MUST]** nur nach dem fragen, was der Plan nicht zeigt — wofür ein Raum genutzt wird, wo der Plan ihn nur nummeriert, Höhen, was seit dem Zeichnen des Plans umgebaut wurde —, und dann mit den übrigen Schritten aus §C in ihrer Reihenfolge fortfahren
- **MUSS [MUST]** benennen, was der Plan zeigt und das Beschreibungsformat nicht ausdrücken kann — zum Beispiel Dachschrägen, Außenwände unterschiedlicher Dicke, einen Schornstein —, statt es stillschweigend wegzulassen
- **MUSS [MUST]**, wo der Plan dem widerspricht, was der Nutzer gesagt hat, den Widerspruch benennen und fragen; keine der beiden Quellen gewinnt stillschweigend
- **DARF NICHT [MUST NOT]** Namen von Personen, eine Adresse oder eine Grundbuchangabe aus dem Plan in die Beschreibung übernehmen; `note` hält die Art des Plans, seinen Maßstab und sein Jahr fest
- **DARF NICHT [MUST NOT]** den Plan in das Ausgabeverzeichnis kopieren, außer der Nutzer verlangt es
- **KANN [MAY]** beide Wege verbinden: einen Plan für eine Etage und das Interview für eine andere, oder das Interview für einen Raum, den der Plan nicht abdeckt

## Akzeptanzkriterien

Diese Kriterien fassen mehrere Anforderungen zusammen; jede Anforderung oben bleibt für sich normativ.

- [ ] Ein Lauf ergibt pro Art eine Beschreibungsdatei, ein `.glb`, einen Prüfbericht, Planzeichnungen und ein Card-Konfigurations-Snippet, in einem vom Nutzer genannten Verzeichnis; der Garten ist ein eigenes Dateipaar (§A)
- [ ] Neuerzeugung aus einer unveränderten Beschreibung ergibt ein byte-identisches `.glb` (§A)
- [ ] Beschreibungen werden nur im Format aus `ha/lovelace-3d-home-description` geschrieben und gelesen, und eine ungültige wird mit Sammlung, Schlüssel und Feld abgelehnt (§B)
- [ ] Schlüssel bleiben unverändert, sobald ein `.glb` übergeben wurde (§B)
- [ ] Jeder Wert, den der Nutzer nicht gemessen hat, ist unter `assumed` festgehalten (§B, §C)
- [ ] Das Interview stellt eine Frage nach der anderen in der vorgeschriebenen Reihenfolge, fragt nie nach Koordinaten und setzt aus der Beschreibungsdatei fort (§C)
- [ ] Der Nutzer bestätigt pro Etage und pro Garten eine Planzeichnung, bevor ein `.glb` erzeugt wird, mit markierten angenommenen Werten (§C)
- [ ] Unstimmigkeiten werden mit dem Nutzer geklärt, nicht stillschweigend korrigiert (§C)
- [ ] Kennungen werden zuletzt erfragt, nach dem Privatsphäre-Hinweis, und keine wird geraten (§C)
- [ ] Der Generator läuft ohne Netzwerk und ohne Abhängigkeiten außer der Standardbibliothek seiner Laufzeit (§D)
- [ ] Erzeugte Dateien erfüllen die Modell-Spec auf der Stufe, die sie beanspruchen: Wände pro Segment geteilt mit aus Quadern zusammengesetzten Öffnungen, vollständige `motion`-Objekte, ein Slab pro Raum, Pflanzen und Beete aus dem Katalog, keine Bilder (§D)
- [ ] Die sechs Budget-Größen werden für jede Datei berichtet (§D)
- [ ] Der Prüfer berichtet jede Regel als bestanden, nicht bestanden oder ungeprüft, endet bei einer nicht bestandenen Regel mit Fehler und arbeitet auf Dateien, die er nicht erzeugt hat (§E)
- [ ] Text aus einer geprüften Datei erreicht den Bericht nur als eine begrenzte Zeile, und der Validator wird nicht aus dem Arbeitsverzeichnis geladen (§E)
- [ ] Das Ergebnis des Khronos-Validators ist enthalten, wenn er lief, und als nicht ausgeführt gemeldet, wenn nicht (§E)
- [ ] Keine Datei mit fehlgeschlagener Prüfung wird als konform übergeben (§E)
- [ ] Die Übergabe nennt Dateien, Stufen, ungeprüfte Regeln, angenommene Maße, die `/local/`-Warnung, wo sie gilt, und ob eine Card verfügbar ist (§F)
- [ ] Generator und Prüfer laufen von einer Kommandozeile ohne den Skill, ein Beschreibungs-Schema existiert, und die Beispiel-Beschreibungen sind durch Tests abgedeckt (§G)
- [ ] Ein gelieferter Grundriss wird vom Skill ohne Skript, Dienst oder Upload gelesen; gedruckte Maße gelten als gemessen und per Maßstab entnommene Werte als `estimate`; der Entwurf wird nie gespiegelt, gegen die gedruckten Zahlen des Plans geprüft und als Planzeichnung bestätigt, bevor ein `.glb` erzeugt wird (§H)
- [ ] Aus einem Plan fragt der Skill nur, was der Plan nicht zeigt, benennt, was das Format nicht ausdrücken kann und was dem Nutzer widerspricht, und übernimmt keine personenbezogenen Daten vom Blatt (§H)
- [ ] Quality-Scale-Marker: nicht Teil der HA-Quality-Scale

## Referenzen

- Quellen abgerufen am 2026-12-25.
- [R1] Khronos Group — glTF 2.0 Specification (Binär-Container, Chunks, Accessors) (P): <https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html>
- [R2] Khronos Group — glTF Validator, auch als npm-Paket `gltf-validator` veröffentlicht (P): <https://github.com/KhronosGroup/glTF-Validator>
- [R3] Versuchslauf für diese Spec, 2026-12-25, Python-3-Standardbibliothek, Node 22, three.js 0.188.0, `gltf-validator` 2.0.0-dev.3.10 — nicht im Repository abgelegt: Ein Skript mit `json` und `struct` schrieb ein 1 012 Byte großes `.glb` mit einem Wandquader und den Modell-Metadaten; `GLTFLoader.parse` lieferte die Nodes `home`, `floor_ground`, `wall_test` mit ihren `extras`; der Validator meldete 0 Fehler, 0 Warnungen, 0 Hinweise
- [R4] Home Assistant — Plant-Monitor-Integration (`source/_integrations/plant.markdown`, Domain `plant`) (P): <https://www.home-assistant.io/integrations/plant/>
- [R5] Home Assistant Developer Docs — Valve-Entität und Cover-Entität (Positionen: 0 geschlossen, 100 offen) (P): <https://developers.home-assistant.io/docs/core/entity/valve/>, <https://developers.home-assistant.io/docs/core/entity/cover/>
- [R6] Home Assistant — HTTP-Integration, „Hosting files" (`/local/` ohne Authentifizierung) (P): <https://www.home-assistant.io/integrations/http/>
- `ha/lovelace-3d-home-description`
- `ha/lovelace-3d-home-devices`
- `ha/lovelace-3d-home-model`
- `ha/lovelace-3d-home-view`
- `ha/upstream-docs-verification`

## Offene Fragen

- **Nur eine reale Wohnung**: Eine Wohnung lief, per Interview und aus einem Plan (Kontext). Ein Garten, eine Treppe und eine Wohnung mit mehreren Etagen liefen nie an einem realen Fall; die offenen Punkte des Formats selbst werden in `ha/lovelace-3d-home-description` geführt.
- **Vorschau ohne die Card**: §F will einen Weg, das Ergebnis ohne Home Assistant anzusehen. Ob das eine kleine eigenständige Viewer-Seite im Skill ist, ein vorhandener Viewer, auf den der Nutzer verwiesen wird, oder nur die Planzeichnung, wurde nicht entschieden.
- **Lesen von Home-Assistant-Daten**: Kennungen kommen vom Nutzer. Ob der Skill sie aus einem Export oder über eine verfügbare Home-Assistant-Verbindung lesen darf und wie das zur Regel passt, die Instanz nicht anzufassen, ist unentschieden.
- **Zuverlässigkeit des Planlesens**: §H beruht auf einem gescannten Plan. Wie oft ein Maß falsch gelesen wird und wie es einer Handskizze oder einem schräg aufgenommenen Foto ergeht, ist unbekannt und wäre durch das Lesen von Plänen zu klären, deren Wohnungen vermessen sind. Die Schwelle von 5 % für Flächen ist eine Festlegung dieser Spec; gedruckte Flächen älterer Pläne enthalten Abzüge — Putz, Dachschrägen, ein nur anteilig gezählter Balkon —, die sie ohne jeden Lesefehler überschreiten.
- **CAD- und BIM-Import**: Das Lesen eines Plans aus einer CAD- oder BIM-Datei wurde nicht untersucht.
- **Erscheinung von Pflanzen über die Zeit**: Eine Pflanze wird in einer Größe erzeugt. Neuerzeugung, während Pflanzen wachsen, ist möglich, aber manuell; eine Bindung an Wachstumsphasen wird in `ha/lovelace-3d-home-model` geführt.
- **Laufzeit der Skripte**: Die Skripte in `scripts/home3d/` sind in Python auf dessen Standardbibliothek geschrieben — worauf die Wahl von JSON für die Beschreibung beruht —, und ihre Tests in `tests/home3d/` laufen über `task test`. Sie liefen unter Python 3.13, 3.14 und 3.15; die Mindestversion darunter ist nicht festgestellt und wäre es, wenn die Tests auf älteren Interpretern liefen.
- **Plugin-Zuordnung**: Welches Plugin des geplanten Drei-Plugin-Splits den Skill trägt — er dient Endanwendern, baut aber auf den Dashboard-Specs auf —, ist unentschieden.
