# Skill: `ha-home-model-generate`

Status: draft

## Kontext

`scripts/home3d generate` macht aus einer Beschreibung ein `.glb`, und `check` prüft es. Für sich allein weiß der Generator nichts vom Interview: Er ignoriert `progress` und würde ein Modell aus einer Beschreibung bauen, deren Pläne niemand bestätigt hat. `ha/lovelace-3d-home-model-generation` §D–§F legen eine Schranke und eine Übergabe darum; dieser Skill ist diese Hülle. Entworfen am 2026-12-25, in keiner echten Sitzung gelaufen.

## Scope

Eine Beschreibung pro Lauf: validieren, Plan-Schranke prüfen, erzeugen, prüfen, übergeben.

## Ziele

- Nur aus einer gültigen Beschreibung erzeugen, deren Pläne alle bestätigt sind
- Budget, Konformitätsstufe, Warnungen, ungeprüfte Regeln und Validator-Status so berichten, wie sie sind
- Das Ergebnis mit dem übergeben, was der Nutzer wissen muss, bevor die Datei in die Nähe von Home Assistant kommt

## Nicht-Ziele

- Das Interview oder jede Änderung an der Beschreibung — `ha-home-describe`
- Ein `.glb` prüfen, das nicht gerade erzeugt wurde — `ha-home-model-check`
- Dateien nach Home Assistant kopieren oder ein Dashboard bearbeiten

## Anforderungen

### Aktivierungs-Trigger

- **MUSS [MUST]** aktivieren bei "generate the 3D model from my description", "build the glb", "regenerate my home model", „erzeuge das 3D-Modell aus meiner Beschreibung"

### Eingaben

- **MUSS [MUST]** `description` erfassen, den Pfad einer Beschreibungsdatei
- **KANN [MAY]** `target_dir` erfassen; Standard ist das Verzeichnis der Beschreibung

### Pre-Flight (in Reihenfolge, Stopp beim ersten Fehler)

- **MUSS [MUST]** `validate` ausführen und bei jedem Fehler stoppen und ihn weitergeben
- **MUSS [MUST]** stoppen und auf `ha-home-describe` verweisen, wenn eine Etage in `progress.plans_confirmed` fehlt oder ein Schritt offen ist

### Erzeugen und prüfen

- **MUSS [MUST]** `generate` ausführen, danach `check` auf der geschriebenen Datei
- **DARF NICHT [MUST NOT]** ein `.glb` bearbeiten; eine Korrektur geht in die Beschreibung, und das Modell wird neu erzeugt
- **MUSS [MUST]** eine nicht bestandene geprüfte Regel als Stopp behandeln: Die Datei wird nicht als brauchbar übergeben

### Übergabe

- **MUSS [MUST]** die sechs Budget-Größen, die Konformitätsstufe, jede Generator-Warnung, die vom Prüfer ungeprüft gelassenen Regeln und ob der Khronos-Validator lief berichten; „nicht gelaufen" wird nie als bestanden berichtet
- **MUSS [MUST]**, wenn das Modell Identifier trägt, wiederholen, dass eine Datei unter `/local/` ohne Authentifizierung ausgeliefert wird
- **MUSS [MUST]** sagen, dass die Card `home-3d-view` nicht gebaut ist, jede gezeigte Card-Konfiguration als für diese ungebaute Card kennzeichnen und die Viewer der Doku-Seite zum Ansehen des Modells nennen

### Verbote

- **DARF NICHT [MUST NOT]** die Beschreibung ändern
- **DARF NICHT [MUST NOT]** in ein Home-Assistant-Konfigurationsverzeichnis schreiben, es sei denn, der Nutzer nennt es

## Akzeptanzkriterien

- [ ] Eine Beschreibung mit unbestätigtem Plan wird nicht erzeugt
- [ ] Eine nicht bestandene geprüfte Regel stoppt die Übergabe
- [ ] Der Bericht trennt bestandene, nicht bestandene und ungeprüfte Regeln und sagt, ob der Validator lief
- [ ] Ein Modell mit Identifiern löst den `/local/`-Hinweis aus
- [ ] Die Übergabe sagt, dass die Card nicht gebaut ist

## Offene Fragen

- **Nie gelaufen**: Der Skill wurde in keiner Sitzung ausgeführt; die Werkzeuge, die er umhüllt, sind getestet, die Hülle nicht.
- **Verfügbarkeit des Validators**: Der Khronos-Validator läuft nur, wo Node.js das npm-Paket `gltf-validator` auflöst. Ob der Skill dessen Installation anbieten soll, wurde nicht entschieden.
