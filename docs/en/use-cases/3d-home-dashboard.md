# From your home to an interactive 3D dashboard

This page describes the whole path from "I have a flat and a garden" to a Home Assistant dashboard that shows them as a 3D model with live lights, doors, blinds, sensors, and plants.

!!! warning "Specified, not built yet"
    This process exists as four draft specs. The plugin ships **no** skill, script, or card for it yet: there is no interview skill, no generator, no checker, and no `home-3d-view` card. The page describes how the pieces are meant to work together once they exist, and what has to be built first. Numbers and file formats can still change.

## What you end up with

- A dashboard card that shows your home as a dollhouse: walls, rooms, doors, windows, furniture, and plants in 3D, on one or several floors.
- Entities where they really are — the ceiling lamp glows in the living room, the blind moves at its window, the temperature stands as a label in the bedroom, the monstera shows when it needs water.
- Direct control: tap a lamp to switch it, tap a sensor for its details. Locks, alarm panels, and garage doors open the details dialog instead of switching on a tap.
- Optionally the garden as a second model beside the house, with lawn, beds, fences, the irrigation valve, and the mower.

## The process at a glance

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

Four things carry the process. Each has its own spec:

| Building block | What it is | Spec |
| --- | --- | --- |
| Description | A JSON file with everything known about the home: rooms, dimensions, openings, plants | `ha/lovelace-3d-home-description` |
| Interview, generator, checker | The skill that asks, and the scripts that build and verify the model | `ha/lovelace-3d-home-model-generation` |
| Model | The `.glb` file with named, self-describing parts | `ha/lovelace-3d-home-model` |
| Card | The Lovelace card that renders the model and binds it to entities | `ha/lovelace-3d-home-view` |

## What has to be built first

Before a user can walk this path, the plugin needs four pieces. The first three do not depend on the card and can be built and tested on their own.

1. **Description schema** — the JSON Schema for the description format, so every description can be validated before generation.
2. **Generator and checker** — two scripts shipped with the skill. The generator reads one description and writes one `.glb`; the checker reads a `.glb` and reports rule by rule whether it meets the model spec. A trial showed that a `.glb` can be written with nothing but the Python standard library and passes the Khronos validator; that trial covered a single box, not a dwelling.
3. **Interview skill** — the skill that leads the conversation, writes the description, draws the plans, and calls the two scripts.
4. **The card** — `home-3d-view`, a TypeScript card built on Lit and three.js with its own placement editor. This is the largest piece. Without it the model files exist but nothing displays them.

## Step by step

### 1. The interview

You start the skill and answer questions about your home, one at a time, in your own language. You never enter coordinates; the skill computes them from what you say.

The order for a dwelling:

1. **Scope** — house, garden, or both; which floors. You can begin with one floor and extend later.
2. **Reference point and north** — one fixed corner of the building, and which way is north.
3. **Floors** — name and order of the storeys.
4. **Rooms** — per floor: shape, clear dimensions between the walls, and how rooms adjoin ("the kitchen is east of the living room and shares its wall").
5. **Heights** — ceiling height per floor, or per room where it differs.
6. **Doors, windows, blinds** — which wall, how far from the corner, how wide, which way a door opens.
7. **Stairs**, then **furniture** — furniture only if you want it.
8. **Beds and plants** — pots, planters, raised beds, and what grows where, with a rough height and spread.
9. **Marked points** — where lamps, sensors, and water outlets sit.
10. **Home Assistant identifiers** — last, and optional.

For a garden the skill asks for the plot and its reference corner, where the house stands on it, the zones (lawn, terrace, beds, driveway, pond), fences, hedges, and gates, then beds and plants, water outlets, and outbuildings.

Three rules protect you during the interview:

- **No invented numbers.** If you do not know a dimension, the skill uses a default or your estimate and marks the value as assumed. It never presents a guess as a measurement.
- **Contradictions come back to you.** Rooms that overlap, a gap no wall explains, a window wider than its wall — the skill asks instead of quietly adjusting.
- **You can stop anywhere.** After every confirmed step the answers are written to the description file, and the interview resumes from that file later.

### 2. The description and the plan drawing

The interview produces the **description**: one JSON file for the dwelling, a separate one for the garden. It is the single source of truth. The generator reads nothing else, and you can open it, correct a number, and regenerate.

After each floor the skill shows you a **plan drawing** — a top-down view with room names, dimensions, areas, doors, and windows, with assumed values visibly marked. Nothing is generated in 3D before you have confirmed the drawing. This is the cheap moment to catch a wrong wall.

### 3. Generating the model

The generator turns each description into a `.glb` file. It runs locally, without network access, and always produces the same file from the same description.

- Walls follow from the room outlines; doors and windows are cut into them.
- Every part gets a fixed name derived from its key in the description — `room_living`, `door_living_kitchen`, `plant_monstera`. These names are what the card refers to.
- Doors, windows, and blinds carry how they move, so the card can animate them without further input.
- Furniture and plants come from a small catalogue of simple shapes. The result is stylised, not photorealistic.

### 4. Checking

The checker inspects each generated file against the model spec and writes a report. Every rule is reported as passed, failed, or **not checked** — the last for rules no program can decide, such as whether the model matches the real building. A file that fails is not handed over as usable.

You receive, per model: the description, the `.glb`, the check report, the plan drawings, and a configuration snippet for the card.

### 5. Bringing the files into Home Assistant

Copy the `.glb` files into the `www` folder of your Home Assistant configuration. They are then reachable under `/local/…`.

!!! danger "Files under `/local/` are not protected by the login"
    Home Assistant serves the `www` folder without authentication. A model that contains entity, area, or floor identifiers reveals which devices exist and where they are to anyone who knows the URL. If your instance is reachable from outside, either generate the model without identifiers and bind entities in the card instead, or keep that in mind when you choose the file name.

Install the card once as a dashboard resource. You do not compile anything; the card comes as a finished file.

### 6. Adding the card

Add the card to a dashboard and paste the snippet from the handover. In its shortest form it names the model file; with a garden it names both:

```yaml
type: custom:home-3d-view
models:
  house:
    url: /local/home/apartment.dwelling.glb
  garden:
    url: /local/home/apartment.garden.glb
```

From here the model is visible: you can rotate it, switch floors, and lower the walls to look into the rooms.

### 7. Placing entities

How much is left to do depends on what you gave the interview:

- **With identifiers in the model**, rooms are already tied to their Home Assistant areas, and doors, windows, blinds, plants, and marked points that carry an entity appear on their own.
- **Without identifiers**, you assign them in the card's editor.

In both cases you place everything else in the editor: pick an entity, click the spot in the 3D view, choose how it appears — a marker, a label with a value, a light that glows, or a part of the model that moves. Placements are stored in the card's configuration, like any other card setting.

## What the dashboard does once it runs

- **Live state** — lamps glow in their colour and brightness, doors and blinds follow their state, sensor values update in place.
- **Interaction** — tap, hold, and double tap work as on other cards and can be configured per placement.
- **Floors and focus** — a floor switcher, a tap on a room to focus it, and saved camera views.
- **Layers** — show or hide lighting, climate, security, covers, and plants, so a full home stays readable.
- **Attention** — entities in a state that needs you, such as an open window or a plant that is due for watering, stand out.

## Living with it

- **Something changed at home** — a wall moved, a plant was repotted. Edit the description or resume the interview, regenerate, and copy the file again. Keys stay the same, so the placements in the card keep pointing at the right parts.
- **A dimension was wrong** — correct the number in the description and regenerate. Doors and windows stay on their wall because they are positioned along it, not by coordinates.
- **You want more detail later** — begin with one floor without furniture and add the rest when you need it.

## Plants and Kamerplanter

Plants are elements of their own in the model, indoors and in the garden. Each plant and each bed can be tied to the one entity that stands for it. With a plant-management integration such as Kamerplanter, where every plant is a device with several sensors, the further values — growth phase, days until watering — are placed next to the plant like any other entity.

One thing is not specified yet: a plant is shown at the size it was described with. It does not grow with its phase or change with the season.

## Limits of the first version

- Straight walls only; no curved walls, sloped ceilings, or split levels.
- A garden consists of flat zones, optionally stepped; no slopes.
- Winding and spiral stairs are approximated by a straight flight.
- Flat colours instead of textures.
- All performance budgets and default dimensions are provisional until a card and a real model have been measured.

## Specs

- `spec/ha/lovelace-3d-home-view`
- `spec/ha/lovelace-3d-home-model`
- `spec/ha/lovelace-3d-home-description`
- `spec/ha/lovelace-3d-home-model-generation`

Related use case: [Build a Lovelace frontend](lovelace-frontend.md), which covers how custom cards are built in general.
