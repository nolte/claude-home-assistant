# HA-Dashboard: Geräte der 3D-Wohnung (Haushaltselemente und ihre Entitäten)

Status: draft

## Kontext

Die 3D-Wohnungsansicht zeigt Entitäten dort, wo sie physisch sind. Die Nachbar-Specs definieren die Bausteine: `ha/lovelace-3d-home-model` gibt einem Modell Anker mit einer `suggest`-Domain, Möbel, Türen, Fenster und Abdeckungen; `ha/lovelace-3d-home-description` hält sie fest; `ha/lovelace-3d-home-model-generation` lässt ein Interview danach fragen; `ha/lovelace-3d-home-view` macht aus jedem Node, der eine Entität trägt, eine Platzierung. Keine davon sagt, **welche Haushaltsdinge eine Wohnung typischerweise enthält und welche Entitäten zu jedem gehören**. Ohne das fragt das Interview „Welche Geräte hast Du?" ohne jeden Anhaltspunkt, und zwei Autoren binden denselben Heizkörper auf zwei verschiedene Arten.

Diese Spec ist dieser Katalog: Für jedes typische Haushaltselement — einen Heizkörper, einen Fernseher, einen Lautsprecher, eine Steckdose, eine Waschmaschine — nennt sie das Modellelement, das dafür steht, die Entität, die es in Home Assistant typischerweise repräsentiert, die weiteren Entitäten, die üblicherweise dazugehören, und die Darstellung, die die Ansicht verwenden soll.

Herkunft der Inhalte: Die hier genannten Entity-Domains, Device-Classes und Zustände wurden aus der Entwicklerdokumentation von Home Assistant gelesen, Entity-Seiten unter `docs/core/entity/`, Commit `50b5188989` (2026-10-16), abgerufen am 2026-12-26 (`[R1]`); die gespeicherten Werte der Device-Classes — die durchgehend verwendete Kleinschreibung, etwa `carbon_monoxide` für das Mitglied `BinarySensorDeviceClass.CO` — wurden aus den Integrationsseiten der Nutzerdokumentation gelesen, Commit `f13a3239a5` (2026-12-25) (`[R2]`). **Kein** Upstream-Fakt ist die Zuordnung eines Haushaltselements zu seinen Entitäten: Home Assistant hat keine Entity-Domain für eine Waschmaschine, einen Kühlschrank oder einen Heizkörper; welche Entitäten ein reales Produkt bereitstellt, entscheidet dessen Integration. Die Spalten mit dem „Typischen" sind die Einschätzung dieser Spec. Sie wurden nicht gegen eine Erhebung über Integrationen oder gegen reale Installationen geprüft — eine Bestandsaufnahme der Entitäten, die die verbreiteten Integrationen je Produktklasse anlegen, würde sie belegen und wurde nicht gemacht, weil dafür der Plattform-Code jeder Integration zu lesen wäre.

Abgrenzung: Wie ein Anker, ein Möbelstück oder eine Öffnung gespeichert wird, gehört `ha/lovelace-3d-home-description` und `ha/lovelace-3d-home-model`; die Darstellungsarten und die Regel für implizite Platzierungen gehören `ha/lovelace-3d-home-view` §D; Pflanzen gehören `ha/lovelace-3d-home-model-generation`. Diese Spec fügt keinem dieser Formate einen Schlüssel hinzu.

Leser: der Autor des Interview-Skills, der Autor der Card und Nutzer, die wissen wollen, was wo zu binden ist.

Quality-Scale-Marker: Der Katalog ist **nicht Teil der HA-Quality-Scale**.

## Ziele

- Dem Interview eine feste Liste von Haushaltselementen geben, nach der es fragt — so gruppiert, dass ein Nutzer je Gruppe antwortet und nicht je Gerät
- Für jedes Element die Entität nennen, die typischerweise dafür steht, mit Domain und — wo Home Assistant eine hat — Device-Class
- Die weiteren Entitäten nennen, die ein Element üblicherweise begleiten, damit sie zusammen gebunden und nicht als einzelne Marker verstreut werden
- Je Element eine Darstellung empfehlen, damit dasselbe Ding in jedem Dashboard gleich aussieht
- Upstream-Fakten und die eigene Einschätzung dieser Spec sichtbar getrennt halten

## Nicht-Ziele

- Eine Liste von Produkten, Marken oder Integrationen
- Eine Zusage, dass ein reales Gerät die hier genannten Entitäten bereitstellt — der Katalog sagt, was typisch ist, die Instanz des Nutzers sagt, was existiert
- Neue Schlüssel im Beschreibungsformat, im Modell oder in der Card-Konfiguration
- Icons, 3D-Formen oder Farben je Element — das Aussehen gehört dem Generator und der Card
- Pflanzen und Gartenbeete, die `ha/lovelace-3d-home-model-generation` abdeckt
- Entitäten ohne Ort in der Wohnung: Personen, Device-Tracker, Kalender, Updates, Helfer

## Anforderungen

### A. Was der Katalog ist

- **MUSS [MUST]** als Liste von **Vorschlägen** gelesen werden: Ein Eintrag sagt, welche Entitäten ein Element typischerweise hat; er behauptet nie, dass eine bestimmte Instanz sie hat
- **DARF NICHT [MUST NOT]** dazu dienen, eine `entity_id` abzuleiten, zu vervollständigen oder zu raten — Kennungen kommen vom Nutzer (`ha/lovelace-3d-home-model-generation` §C)
- **MUSS [MUST]** Entity-Domains, Device-Classes und Zustände genau so benennen wie die Dokumentation von Home Assistant — eine Device-Class mit ihrem gespeicherten Wert [R2] — und **DARF NICHT [MUST NOT]** eine Device-Class nennen, die die Dokumentation für die Domain nicht aufführt [R1]
- **MUSS [MUST]** ein Element kennzeichnen, dessen typische Entitäten die Wahl einer Integration sind und keine eigene Home-Assistant-Domain — das sind die Einträge mit dem Vermerk „keine eigene Domain" in §C
- **KANN [MAY]** um ein fehlendes Element erweitert werden; eine Ergänzung folgt §B und wird gegen die Upstream-Dokumentation geprüft, wie `ha/upstream-docs-verification` es verlangt

### B. Aufbau eines Eintrags

Jeder Eintrag in §C hat diese fünf Teile:

| Teil | Bedeutung |
| --- | --- |
| Element | Das Haushaltsding, wie ein Nutzer es nennt |
| Im Modell | Das Modellelement, das dafür steht, und wo es typischerweise sitzt: ein `anchor` mit seinem Elternelement, ein Möbelstück eines Typs aus `ha/lovelace-3d-home-description` §G oder eine Öffnung |
| Primäre Entität | Die eine Entität, die das Element repräsentiert: Domain und, wo vorhanden, Device-Class in Klammern. Das `suggest` des Ankers ist diese Domain |
| Weitere Entitäten | Entitäten, die das Element typischerweise begleiten, als Domain (Device-Class) |
| Darstellung | Die für die primäre Entität empfohlene Platzierungsart aus `ha/lovelace-3d-home-view` §D und der Zustand, den sie zeigt |

- **MUSS [MUST]** jedem Eintrag genau eine primäre Entität geben; ein Element, das in Home Assistant zwei Dinge ist (eine Steckdose, die schaltet und misst), nennt als primär diejenige, die der Nutzer bedient
- **MUSS [MUST]** die Darstellung aus den Arten `marker`, `label`, `light`, `object` und `zone` wählen und **DARF NICHT [MUST NOT]** der Regel für implizite Platzierungen aus `ha/lovelace-3d-home-view` §D widersprechen — wo die Empfehlung von der impliziten Art abweicht, nennt die Konfiguration die Platzierung ausdrücklich

### C. Katalog

**Heizung und Klima**

| Element | Im Modell | Primäre Entität | Weitere Entitäten | Darstellung |
| --- | --- | --- | --- | --- |
| Heizkörper mit Thermostat | `anchor` an einer Wand, typischerweise unter einem Fenster | `climate` | `sensor` (`temperature`), `sensor` (`battery`), `binary_sensor` (`window`) des Fensters darüber | `label`: aktuelle Temperatur, eingefärbt nach `hvac_action` |
| Fußbodenheizung | der Raum selbst; `anchor` am Raum für das Wandthermostat | `climate` | `sensor` (`temperature`), `sensor` (`humidity`) | `zone`: Tönung der Bodenplatte des Raums nach `hvac_action` |
| Klimagerät | `anchor` hoch an einer Wand | `climate` | `sensor` (`temperature`), `sensor` (`power`) | `marker`, eingefärbt nach `hvac_action` |
| Ventilator, Deckenventilator | `anchor` am Raum oder an der Decke | `fan` | — | `marker`: an, aus |
| Luftbefeuchter, Luftentfeuchter | `anchor` am Raum | `humidifier` (`humidifier`, `dehumidifier`) | `sensor` (`humidity`) | `marker`: an, aus |
| Warmwasserbereiter, Boiler | Möbel `appliance` | `water_heater` | `sensor` (`temperature`), `sensor` (`energy`) | `label`: aktuelle Temperatur |
| Raumklima-Sensor | `anchor` an einer Wand in Atemhöhe | `sensor` (`temperature`) | `sensor` (`humidity`), `sensor` (`carbon_dioxide`), `sensor` (`battery`) | `label`: Wert |

**Licht und Strom**

| Element | Im Modell | Primäre Entität | Weitere Entitäten | Darstellung |
| --- | --- | --- | --- | --- |
| Deckenleuchte, Wandleuchte | `anchor` an der Decke oder an einer Wand | `light` | — | `light`: an, aus, Helligkeit, Farbe |
| Stehlampe, Tischlampe | `anchor` am Raum oder auf einem Möbel | `light`, oder `switch` (`outlet`) bei einer Lampe an einer geschalteten Steckdose | — | `light` |
| Steckdose | `anchor` an einer Wand | `switch` (`outlet`) | `sensor` (`power`), `sensor` (`energy`) | `marker`: an, aus |
| Wandschalter, Taster | `anchor` an einer Wand neben einer Tür | `event` (`button`), oder `switch` (`switch`) | `sensor` (`battery`) | `marker` |
| Stromzähler | `anchor` an einer Wand | `sensor` (`energy`) | `sensor` (`power`) | `label`: Wert |

**Türen, Fenster und Beschattung**

| Element | Im Modell | Primäre Entität | Weitere Entitäten | Darstellung |
| --- | --- | --- | --- | --- |
| Tür mit Kontakt | die Öffnung `door` | `binary_sensor` (`door`) | `sensor` (`battery`) | `object`: das Türblatt bewegt sich |
| Fenster mit Kontakt | die Öffnung `window` | `binary_sensor` (`window`) | `sensor` (`battery`) | `object`: der Flügel bewegt sich |
| Rollladen, Jalousie, Rollo, Vorhang, Markise | das `cover` einer Öffnung | `cover` (`shutter`, `blind`, `shade`, `curtain`, `awning`) | — | `object`: folgt der Position |
| Garagentor, Tor | die Öffnung `door` oder das Tor des Gartens | `cover` (`garage`, `gate`) | `binary_sensor` (`garage_door`) | `object`: folgt der Position |
| Türschloss | `anchor` an der Öffnung `door` | `lock` | `binary_sensor` (`door`), `sensor` (`battery`) | `marker`: verriegelt, entriegelt, verklemmt |
| Türklingel | `anchor` an einer Wand neben der Eingangstür | `event` (`doorbell`) | `camera` | `marker` |

**Unterhaltung**

| Element | Im Modell | Primäre Entität | Weitere Entitäten | Darstellung |
| --- | --- | --- | --- | --- |
| Fernseher | `anchor` an einer Wand oder auf einem Möbel `shelf` | `media_player` (`tv`) | `switch` (`outlet`), `sensor` (`power`) | `marker`: aus, bereit, spielt, pausiert |
| Lautsprecher, Musikanlage | `anchor` am Raum oder auf einem Möbel | `media_player` (`speaker`) | — | `marker`: aus, bereit, spielt, pausiert |
| AV-Receiver | `anchor` auf einem Möbel `shelf` | `media_player` (`receiver`) | — | `marker`: aus, bereit, spielt, pausiert |

**Haushaltsgeräte**

| Element | Im Modell | Primäre Entität | Weitere Entitäten | Darstellung |
| --- | --- | --- | --- | --- |
| Waschmaschine, Wäschetrockner, Geschirrspüler | Möbel `appliance` | `sensor` (`enum`) für den Programmzustand — keine eigene Domain | `binary_sensor` (`running`), `binary_sensor` (`door`), `sensor` (`timestamp` oder `duration`) für das Ende, `sensor` (`power`), `sensor` (`energy`) | `marker`: bereit, läuft, fertig |
| Kühlschrank, Gefrierschrank | Möbel `appliance` | `sensor` (`temperature`) — keine eigene Domain | `binary_sensor` (`door`), `binary_sensor` (`problem`) | `label`: Temperatur |
| Backofen, Kochfeld | Möbel `appliance` oder `counter` | `sensor` (`temperature`) — keine eigene Domain | `binary_sensor` (`running`), `sensor` (`power`) | `marker`: aus, läuft |
| Kaffeemaschine und andere Kleingeräte an einer geschalteten Steckdose | `anchor` auf einem Möbel `counter` | `switch` (`outlet`) — keine eigene Domain | `sensor` (`power`) | `marker`: an, aus |
| Saugroboter | `anchor` am Raum an seiner Ladestation | `vacuum` | `sensor` (`battery`) | `marker`: angedockt, reinigt, kehrt zurück, Fehler |

**Sicherheit und Anwesenheit**

| Element | Im Modell | Primäre Entität | Weitere Entitäten | Darstellung |
| --- | --- | --- | --- | --- |
| Rauchmelder | `anchor` an der Decke | `binary_sensor` (`smoke`) | `sensor` (`battery`), `binary_sensor` (`tamper`) | `marker`, bei `on` hervorgehoben |
| Kohlenmonoxid- oder Gasmelder | `anchor` an einer Wand oder an der Decke | `binary_sensor` (`carbon_monoxide`, `gas`) | `sensor` (`battery`) | `marker`, bei `on` hervorgehoben |
| Wassermelder | `anchor` am Raum auf Bodenhöhe | `binary_sensor` (`moisture`) | `sensor` (`battery`) | `marker`, bei `on` hervorgehoben |
| Bewegungsmelder | `anchor` hoch an einer Wand oder an der Decke | `binary_sensor` (`motion`) | `sensor` (`illuminance`), `sensor` (`battery`) | `marker` |
| Präsenz- oder Belegungssensor | `anchor` an der Decke | `binary_sensor` (`occupancy`, `presence`) | `sensor` (`illuminance`) | `zone`: Tönung der Bodenplatte des Raums, solange belegt |
| Kamera | `anchor` hoch an einer Wand | `camera` | `binary_sensor` (`motion`) | `marker`; Tap öffnet das Bild |
| Sirene | `anchor` an einer Wand | `siren` | — | `marker`, bei `on` hervorgehoben |
| Alarmzentrale | `anchor` an einer Wand neben der Eingangstür | `alarm_control_panel` | — | `marker`: unscharf, scharf, ausgelöst |

**Wasser und Garten**

| Element | Im Modell | Primäre Entität | Weitere Entitäten | Darstellung |
| --- | --- | --- | --- | --- |
| Hauptwasserventil, Gartenwasserhahn, Bewässerungsventil | `anchor` an einer Wand oder an einer Gartenzone | `valve` (`water`) | `sensor` (`volume_flow_rate`), `sensor` (`water`) | `marker`: offen, geschlossen |
| Bodenfeuchte-Sensor | `anchor` an einem Beet, einer Pflanze oder einer Gartenzone | `sensor` (`moisture`) | `sensor` (`temperature`), `sensor` (`battery`) | `label`: Wert |
| Mähroboter | `anchor` an einer Gartenzone an seiner Ladestation | `lawn_mower` | `sensor` (`battery`) | `marker`: angedockt, mäht, kehrt zurück, Fehler |
| Wetterstation | `anchor` an einer Gartenzone oder auf einem Balkon | `sensor` (`temperature`) | `sensor` (`humidity`), `sensor` (`wind_speed`), `sensor` (`precipitation`), `sensor` (`illuminance`) | `label`: Wert |

- **MUSS [MUST]** die Tabellen oben als den vollständigen Katalog dieser Revision behandeln; alles andere wird als `anchor` beschrieben, dessen `suggest` die Domain der Entität ist, die der Nutzer nennt

### D. Verwendung im Interview

- **MUSS [MUST]** nach Haushaltselementen **gruppenweise** in der Reihenfolge von §C fragen, eine Frage je Gruppe und Raum — „Gibt es in diesem Raum eine Heizung, und welcher Art?" — und **DARF NICHT [MUST NOT]** den Katalog Element für Element abgehen
- **MUSS [MUST]** eine Gruppe, von der der Nutzer gesagt hat, dass er sie nicht in Home Assistant hat, für den Rest des Interviews überspringen
- **MUSS [MUST]** ein Element als das Modellelement festhalten, das sein Eintrag nennt: ein `anchor` mit `suggest` gleich der Domain der primären Entität, angehängt an den Raum, die Wand, die Öffnung oder das Möbel, das der Eintrag angibt; ein stehendes Gerät als Möbel des genannten Typs mit einem daran angehängten `anchor`
- **MUSS [MUST]** ein Element dort platzieren, wo der Nutzer es angibt; die Lage im Eintrag („unter einem Fenster", „an der Decke") ist ein Default, den das Interview vorschlägt und als angenommen markiert (`ha/lovelace-3d-home-description`, `assumed`), wenn der Nutzer keine nennt
- **MUSS [MUST]** Kennungen nur im Schritt `bindings` erfragen und bei einem Element mit weiteren Entitäten zuerst nach der primären fragen; weitere Entitäten sind optional
- **DARF NICHT [MUST NOT]** für eine weitere Entität, die ihren Ort mit der primären teilt, einen eigenen Anker anlegen — ein Element ist ein Anker

### E. Verwendung in der Ansicht

- **SOLLTE [SHOULD]** die Darstellung des Eintrags verwenden, wenn die Konfiguration eine Platzierung für das Element nennt
- **SOLLTE [SHOULD]** die weiteren Entitäten eines Elements über die primäre Platzierung zeigen — in ihrem Tooltip, ihrem Label oder dem More-Info-Dialog der primären Entität — statt als eigene Marker am selben Punkt
- **MUSS [MUST]** einen Sicherheitseintrag „bei `on` hervorgehoben" so zeigen, dass es nicht allein von der Farbe abhängt, wie `ha/lovelace-3d-home-view` §J es für Zustände verlangt

## Akzeptanzkriterien

- [ ] Ein Eintrag ist ein Vorschlag und dient nie dazu, eine `entity_id` abzuleiten oder zu raten (§A)
- [ ] Jede Domain, Device-Class und jeder Zustand im Katalog steht in der Dokumentation von Home Assistant für diese Domain, Device-Classes mit ihrem gespeicherten Wert (§A)
- [ ] Elemente ohne eigene Home-Assistant-Domain sind mit „keine eigene Domain" gekennzeichnet (§A, §C)
- [ ] Jeder Eintrag hat die fünf Teile aus §B und genau eine primäre Entität (§B)
- [ ] Jede Darstellung ist eine der Platzierungsarten aus `ha/lovelace-3d-home-view` §D (§B)
- [ ] Der Katalog deckt Heizung und Klima, Licht und Strom, Türen, Fenster und Beschattung, Unterhaltung, Haushaltsgeräte, Sicherheit und Anwesenheit sowie Wasser und Garten ab (§C)
- [ ] Das Interview fragt je Gruppe und Raum, überspringt Gruppen, die der Nutzer nicht hat, und hält jedes Element als das Modellelement fest, das sein Eintrag nennt (§D)
- [ ] Eine Lage, die aus einem Eintrag statt vom Nutzer stammt, ist als angenommen markiert (§D)
- [ ] Ein Element ergibt einen Anker; weitere Entitäten bekommen am selben Ort keinen eigenen Anker (§D)
- [ ] Weitere Entitäten werden über die primäre Platzierung gezeigt, und Sicherheitszustände verlassen sich nicht allein auf Farbe (§E)

## Referenzen

- Quellen abgerufen am 2026-12-26.
- [R1] Home Assistant Developer Docs — Entity-Seiten `docs/core/entity/`, Commit `50b5188989` (2026-10-16): `alarm-control-panel`, `binary-sensor`, `camera`, `climate`, `cover`, `event`, `fan`, `humidifier`, `lawn-mower`, `light`, `lock`, `media-player`, `sensor`, `siren`, `switch`, `vacuum`, `valve`, `water-heater` (Domains, Device-Classes, Zustände) (P): <https://developers.home-assistant.io/docs/core/entity/>
- [R2] Home Assistant — Integrationsseiten `source/_integrations/`, Commit `f13a3239a5` (2026-12-25): `binary_sensor`, `cover`, `event`, `humidifier`, `media_player`, `sensor`, `switch`, `valve` (gespeicherte Werte der Device-Classes) (P): <https://www.home-assistant.io/integrations/>
- `ha/lovelace-3d-home-description`
- `ha/lovelace-3d-home-model`
- `ha/lovelace-3d-home-model-generation`
- `ha/lovelace-3d-home-view`
- `ha/upstream-docs-verification`

## Offene Fragen

- **Typische Entitäten sind ungeprüft**: Die Zuordnung von Elementen und Entitäten ist die Einschätzung dieser Spec (siehe Kontext). Belegt wird sie, indem gelesen wird, was die verbreiteten Integrationen je Produktklasse anlegen; bis dahin kann ein Eintrag Entitäten nennen, die ein reales Gerät nicht hat, oder solche auslassen, die es hat.
- **Das Modell hält das Element nicht fest**: Ein Anker speichert nur `suggest`, eine Domain. Dass ein `climate`-Anker ein Heizkörper und kein Klimagerät ist, geht nach dem Interview verloren, sodass weder der Generator noch die Card je Element ein Icon oder eine Form wählen können. Ein Schlüssel, der den Katalogeintrag nennt, bräuchte Änderungen an `ha/lovelace-3d-home-description`, `ha/lovelace-3d-home-model` und am Generator; nicht entschieden.
- **Maschinenlesbarer Katalog**: Den Katalog gibt es nur als Tabellen in dieser Spec. Ob der Interview-Skill und die Card ihn aus einer Datendatei lesen und wo diese liegt, ist unentschieden.
- **Formen für Geräte**: Die Möbeltypen kennen keinen Fernseher, Heizkörper oder Lautsprecher; solche Elemente sind Anker ohne Geometrie. Ob der Generator sie zeichnen soll, ist offen.
- **Energie- und Netzwerktechnik**: Photovoltaik-Wechselrichter, Hausbatterien, Wallboxen, Router und Access-Points stehen nicht im Katalog. Sie wurden ausgelassen, um die erste Revision auf das zu beschränken, was in Räumen steht; nicht untersucht.
