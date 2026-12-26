# Skill: `ha-home-describe`

Status: draft

## Kontext

Ein 3D-Wohnungsmodell wird aus einer Beschreibungsdatei erzeugt (`ha/lovelace-3d-home-description`). Diese Datei schreibt niemand von Hand: Sie enthält Raumumrisse als Koordinaten, wandbezogene Abstände und Buchführung über angenommene Werte. `ha/lovelace-3d-home-model-generation` §C spezifiziert ein Interview, das sie erzeugt; dieser Skill ist dieses Interview, und §H jener Spec lässt ihn von einem Grundriss ausgehen, den der Nutzer liefert. Er wurde am 2026-12-25 entworfen. Sein Vorgehen wurde am 2026-12-26 einmal in einer Arbeitssitzung für eine echte Wohnung befolgt, per Interview und aus einem Plan; als geladener Plugin-Skill lief er nicht.

## Scope

Eine Beschreibung — eine Wohnung oder ein Garten — pro Lauf: angelegt, erweitert oder fortgesetzt. Der Skill fragt, berechnet Koordinaten, schreibt die Datei, validiert sie und zeichnet mit `scripts/home3d` den Plan je Etage.

## Ziele

- Eine Wohnung oder einen Garten über Fragen erfassen, die ein Bewohner beantworten kann, ohne in jeder Ecke zu messen
- Gemessene, geschätzte und per Standard gesetzte Werte in der Datei und in allem Gezeigten auseinanderhalten
- Die Planzeichnung jeder Etage bestätigen lassen, bevor ein Modell erzeugt wird
- Allein aus der Beschreibungsdatei fortsetzen

## Nicht-Ziele

- Ein `.glb` erzeugen oder prüfen — `ha-home-model-generate`, `ha-home-model-check`
- Zwischen Wohnung, Garten oder beidem entscheiden — `ha-home-solution`
- Eine Home-Assistant-Instanz lesen oder einen Plan aus einer CAD- oder BIM-Datei importieren

## Anforderungen

### Aktivierungs-Trigger

- **MUSS [MUST]** aktivieren bei "describe my flat / house / garden for the 3D dashboard", "continue the home interview", "add the upper floor to my home description", „beschreibe meine Wohnung für das 3D-Dashboard", „mach mit dem Wohnungs-Interview weiter"

### Eingaben

- **MUSS [MUST]** `kind` (`dwelling` oder `garden`), `name` und `target_dir` erfassen
- **KANN [MAY]** `description` erfassen, eine bestehende Datei zum Fortsetzen oder Erweitern

### Interview

- **MUSS [MUST]** `ha/lovelace-3d-home-model-generation` §C folgen: eine Frage auf einmal, in der Sprache des Nutzers, in der Schrittfolge aus `ha/lovelace-3d-home-description` §J
- **DARF NICHT [MUST NOT]** den Nutzer nach Koordinaten fragen; er berechnet Umrisse, Positionen, Kanten und Abstände aus Längen, Nachbarschaften und Abständen von einer Ecke
- **MUSS [MUST]** jeden per Standard gesetzten oder geschätzten Wert unter `assumed` festhalten und ihn als angenommen benennen, wann immer er gezeigt wird
- **MUSS [MUST]** die Datei nach jedem bestätigten Schritt schreiben und `validate` ausführen; der eine Fehler, den eine Wohnungsdatei vor ihrer ersten Etage zeigt, ist bis zum Schritt `floors` erwartet
- **MUSS [MUST]** Widersprüche an den Nutzer zurückgeben, statt Zahlen anzupassen
- **MUSS [MUST]** nach jeder Etage den Plan mit `plan` zeichnen, ihn bestätigen lassen und die Etage erst dann in `progress.plans_confirmed` führen; eine spätere Änderung an Raum, Wand oder Öffnung dieser Etage entfernt sie wieder
- **MUSS [MUST]** `floor_id`, `area_id` und `entity_id` zuletzt und als optional erfragen, nach dem Hinweis, dass eine Datei mit ihnen verrät, welche Entitäten existieren, und dass Dateien unter `/local/` ohne Authentifizierung ausgeliefert werden; er **DARF** einen Identifier **NICHT [MUST NOT]** raten

### Grundriss

- **MUSS [MUST]** beim Klären des Umfangs anbieten, von einem Grundriss auszugehen, den der Nutzer als Bild oder PDF liefert, und `ha/lovelace-3d-home-model-generation` §H folgen, wenn der Nutzer das tut
- **MUSS [MUST]** den Plan selbst lesen, ohne Skript oder Dienst, und **DARF** ihn **NICHT [MUST NOT]** irgendwohin senden oder ungefragt in das Zielverzeichnis kopieren
- **MUSS [MUST]** Räume und Öffnungen aus dem Plan in einem Durchgang entwerfen, gedruckte Maße als gemessen nehmen, per Maßstab entnommene Werte unter `assumed` als `estimate` führen und den Plan nie spiegeln
- **MUSS [MUST]** Abweichungen gegen die gedruckten Zahlen des Plans, das vom Format nicht Ausdrückbare und Widersprüche zu den Angaben des Nutzers benennen und `rooms` und `openings` offen lassen, bis der Nutzer die Planzeichnung bestätigt
- **DARF NICHT [MUST NOT]** Namen von Personen oder eine Adresse aus dem Plan in die Beschreibung übernehmen

### Bericht

- **MUSS [MUST]** den Dateipfad, die angenommenen Werte und ob die Datei Identifier trägt benennen und auf `ha-home-model-generate` verweisen

### Verbote

- **DARF NICHT [MUST NOT]** ein `.glb` erzeugen
- **DARF NICHT [MUST NOT]** einen Schlüssel umbenennen oder wiederverwenden, sobald ein aus der Datei erzeugtes Modell übergeben wurde
- **DARF NICHT [MUST NOT]** Schlüssel schreiben, die das Beschreibungsformat nicht definiert

## Akzeptanzkriterien

- [ ] Das Interview stellt eine Frage auf einmal und fragt nie nach einer Koordinate
- [ ] Jeder per Standard gesetzte oder geschätzte Wert steht unter `assumed`
- [ ] Die Datei validiert nach jedem Schritt ab `floors`
- [ ] Keine Etage steht in `plans_confirmed`, ohne dass der Nutzer ihre Zeichnung bestätigt hat
- [ ] Aus einem gelieferten Grundriss werden Räume und Öffnungen entworfen, ohne nach ihnen zu fragen, per Maßstab entnommene Werte stehen als `estimate`, und nichts wird erzeugt, bevor der Nutzer die Planzeichnung bestätigt
- [ ] Identifier werden zuletzt erfragt, nach dem `/local/`-Hinweis, und keiner wird geraten
- [ ] Ein erneuter Aufruf mit der Datei setzt beim ersten offenen Schritt fort

## Offene Fragen

- **Einmal gelaufen, nicht als geladener Skill**: Eine echte Wohnung wurde erfasst, indem dieses Vorgehen in einer Arbeitssitzung befolgt wurde; das Interview legte Räume mehrfach falsch, bis ein Plan sie klärte. Wie viele Fragen eine typische Wohnung braucht, wo Nutzer aufgeben und wie sich der Skill verhält, wenn er aus dem Plugin geladen wird, ist unbekannt und wäre durch Läufe als Skill an weiteren Wohnungen zu klären.
- **Resume-Datensatz**: Der Skill hält seinen Zustand in der Beschreibungsdatei und schreibt keinen `.resume/`-Datensatz. Ob das den geerbten Kontrakt `claude/resumable-work` erfüllt, wurde nicht gegen jene Spec geprüft.
