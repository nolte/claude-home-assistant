# Von Deiner Wohnung zum interaktiven 3D-Dashboard

Diese Seite beschreibt den ganzen Weg von „ich habe eine Wohnung und einen Garten" bis zu einem Home-Assistant-Dashboard, das beides als 3D-Modell zeigt — mit Lichtern, Türen, Rollläden, Sensoren und Pflanzen im Live-Zustand.

!!! warning "Spezifiziert, noch nicht gebaut"
    Dieser Prozess existiert als vier Spec-Entwürfe. Das Plugin liefert dafür noch **keinen** Skill, kein Skript und keine Card: Es gibt keinen Interview-Skill, keinen Generator, keinen Prüfer und keine Card `home-3d-view`. Die Seite beschreibt, wie die Teile zusammenspielen sollen, sobald sie existieren, und was zuerst gebaut werden muss. Zahlen und Dateiformate können sich noch ändern.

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

## Was zuerst gebaut werden muss

Bevor ein Nutzer diesen Weg gehen kann, braucht das Plugin vier Teile. Die ersten drei hängen nicht von der Card ab und lassen sich für sich bauen und testen.

1. **Beschreibungs-Schema** — das JSON Schema für das Beschreibungsformat, damit jede Beschreibung vor der Erzeugung validiert werden kann.
2. **Generator und Prüfer** — zwei Skripte, die mit dem Skill ausgeliefert werden. Der Generator liest eine Beschreibung und schreibt ein `.glb`; der Prüfer liest ein `.glb` und berichtet Regel für Regel, ob es die Modell-Spec erfüllt. Ein Versuch hat gezeigt, dass sich ein `.glb` allein mit der Python-Standardbibliothek schreiben lässt und den Khronos-Validator besteht; dieser Versuch umfasste einen einzelnen Quader, keine Wohnung.
3. **Interview-Skill** — der Skill, der das Gespräch führt, die Beschreibung schreibt, die Pläne zeichnet und die beiden Skripte aufruft.
4. **Die Card** — `home-3d-view`, eine TypeScript-Card auf Basis von Lit und three.js mit eigenem Platzierungs-Editor. Das ist das größte Teil. Ohne sie existieren die Modelldateien, aber nichts zeigt sie an.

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
