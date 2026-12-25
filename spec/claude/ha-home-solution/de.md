# Skill: `ha-home-solution`

Status: draft

## Kontext

Der Weg von einer Wohnung zum 3D-Modell hat drei Skills — `ha-home-describe`, `ha-home-model-generate`, `ha-home-model-check` — und zwei Arten von Modell, Wohnung und Garten, jede mit eigener Datei und eigenem Lauf. Wer sagt „ich möchte mein Haus in 3D auf dem Dashboard", soll nicht wissen müssen, welcher davon zuerst kommt. Dieser Skill ist die Front Door dieser Familie, geformt wie seine `*-solution`-Geschwister. Die Card, die das Modell anzeigen würde, `home-3d-view`, ist in `ha/lovelace-3d-home-view` spezifiziert und nicht gebaut; die Familie endet deshalb bei einem geprüften `.glb`. Entworfen am 2026-12-25, in keiner echten Sitzung gelaufen.

## Scope

Den Nutzer anhand der vorhandenen Dateien auf dem Weg verorten, die Läufe je Modell planen und die zuständigen Skills dispatchen. Der Skill erzeugt selbst keine Datei.

## Ziele

- Den Nutzer beim gewünschten Ergebnis starten lassen, ohne dass er einen Skill wählt
- Wohnung und Garten als getrennte Läufe in sinnvoller Reihenfolge planen
- Vor dem Planen ehrlich sagen, dass noch keine Card das Modell anzeigt

## Nicht-Ziele

- Interview-Fragen stellen, erzeugen oder prüfen — das tun die zuständigen Skills
- Die Card `home-3d-view` bauen — Lovelace-Authoring-Arbeit für `ha-lovelace-solution`
- In eine laufende Home-Assistant-Instanz deployen
- Routing vom übergeordneten `ha-solution`, das diese Familie noch nicht kennt

## Anforderungen

### Aktivierungs-Trigger

- **MUSS [MUST]** aktivieren bei "I want my flat / house / garden as a 3D dashboard", "what do I do next with my home description", „ich möchte meine Wohnung als 3D-Dashboard", „wie komme ich zu einem 3D-Modell meines Gartens"

### Eingaben

- **MUSS [MUST]** `requirement` erfassen, was der Nutzer sehen will, in Prosa
- **KANN [MAY]** `target_dir` und `scope` (Wohnung, Garten oder beides) erfassen; er fragt nach, was fehlt

### Verortung

- **MUSS [MUST]** sagen, dass die Card nicht gebaut ist, bevor er einen Plan vorlegt
- **MUSS [MUST]** je Art aus den Dateien in `target_dir` bestimmen, wo der Nutzer steht — keine Beschreibung, ein laufendes Interview, bereit zum Erzeugen, ein zu prüfendes Modell — statt aus einer Erzählung über eine frühere Sitzung

### Plan und Dispatch

- **MUSS [MUST]** eine Wohnung und einen Garten als getrennte Läufe planen und, wo beides gewünscht ist, die Wohnung zuerst
- **MUSS [MUST]** die Läufe in Reihenfolge vorlegen und vor dem Dispatch auf Freigabe warten
- **MUSS [MUST]** den zuständigen Skill zur Laufzeit aus dem aktuellen `ha-home-*`-Inventar auflösen
- **MUSS [MUST]** stoppen, wenn ein dispatchter Skill stoppt, und den Grund weitergeben
- **DARF NICHT [MUST NOT]** `ha-home-model-reviewer` als Schritt eines Laufs dispatchen oder sein Urteil als Schranke behandeln; der Abschlussbericht darf auf ihn als optionales, unabhängiges Review verweisen

### Bericht

- **MUSS [MUST]** je Modell die Dateien und die Konformitätsstufe so aufführen, wie der erzeugende Skill sie berichtet hat, und wiederholen, dass noch keine Card das Modell anzeigt

### Verbote

- **DARF NICHT [MUST NOT]** die Arbeit eines zuständigen Skills inline erledigen
- **DARF NICHT [MUST NOT]** das Ergebnis als funktionierendes Dashboard beschreiben

## Akzeptanzkriterien

- [ ] Dem Nutzer wird gesagt, dass die Card nicht gebaut ist, bevor ein Plan gezeigt wird
- [ ] Wohnung und Garten erscheinen als getrennte Läufe, die Wohnung zuerst
- [ ] Nichts wird dispatcht, bevor der Plan freigegeben ist
- [ ] Ein Stopp in einem dispatchten Skill beendet den Lauf
- [ ] Der Reviewer-Agent wird nie im Ablauf dispatcht

## Offene Fragen

- **Nie gelaufen**: Der Skill wurde in keiner Sitzung ausgeführt.
- **Übergeordnetes Routing**: `ha-solution` klassifiziert in fünf Domänen und routet nicht hierher. Ob die Wohnungsmodell-Familie dort ein sechster Eintrag wird oder nur über ihre eigenen Trigger erreichbar bleibt, ist unentschieden.
- **Plugin-Zuordnung**: Welches Plugin des geplanten Drei-Plugin-Splits die Familie trägt, ist unentschieden, wie in `ha/lovelace-3d-home-model-generation` festgehalten.
- **Wenn die Card existiert**: Ein weiterer Skill, der die Dateien nach Home Assistant bringt und die Card konfiguriert, gehört zu dieser Familie, sobald `home-3d-view` gebaut ist; er ist nicht spezifiziert.
