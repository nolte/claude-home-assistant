# From your home to an interactive 3D dashboard

This page describes the whole path from "I have a flat and a garden" to a Home Assistant dashboard that shows them as a 3D model with live lights, doors, blinds, sensors, and plants.

!!! warning "The model path is built, the card is not"
    Steps 1 to 4 work today: the skills `ha-home-describe`, `ha-home-model-generate`, and `ha-home-model-check` — or `ha-home-solution` as the single entry point — take you from an interview to a checked `.glb`. The `home-3d-view` card does **not** exist yet, so steps 5 to 7 describe what is specified, not what you can do: until the card is built you can open the model in the viewers listed under [Testing and opening the model yourself](#testing-and-opening-the-model-yourself), but not as a live dashboard. The specs are drafts; numbers and file formats can still change.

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

## What exists and what is missing

The path needs four pieces. Three exist; the fourth is the largest.

1. **Description schema and validator** — exist in `scripts/home3d/`. Every description is validated before anything is drawn or generated.
2. **Generator, checker, and plan drawing** — exist in the same package, written on the Python standard library alone. The generator reads one description and writes one `.glb`; the checker reads any `.glb` and reports rule by rule whether it meets the model spec. They are tested against two made-up examples — a house with two floors and a garden — whose models pass the Khronos validator; no real dwelling has been run through them yet.
3. **Skills** — `ha-home-describe` leads the interview, writes the description, and draws the plans; `ha-home-model-generate` and `ha-home-model-check` call the scripts; `ha-home-solution` is the entry point that picks the right one.
4. **The card** — `home-3d-view`, a TypeScript card built on Lit and three.js with its own placement editor, is **not built**. Without it the model files exist but no dashboard displays them.

You can also run the scripts without the skills:

```bash
python3 scripts/home3d validate my-home.dwelling.json   # check the description
python3 scripts/home3d plan my-home.dwelling.json       # one plan drawing (SVG) per floor
python3 scripts/home3d generate my-home.dwelling.json   # write my-home.dwelling.glb
python3 scripts/home3d check my-home.dwelling.glb       # rule-by-rule report
```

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

**If you have a floor plan**, hand it over instead: a scan, a photo, or a PDF. The skill reads the rooms, their printed dimensions, wall thicknesses, doors, and windows from it, drafts the description in one pass, and shows you the plan drawing to confirm. It then asks only what the plan does not show — what each room is used as, ceiling heights, what was rebuilt since. Printed dimensions count as measured; anything read off the drawing by scale is marked as assumed. The plan stays on your machine, and no names or addresses printed on it are copied. What the format cannot express yet, such as sloped ceilings, is named, not dropped. This path was tried on one scanned building plan so far; check the drawing carefully.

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

If you want to see the model with your own eyes before it goes anywhere near Home Assistant, see [Testing and opening the model yourself](#testing-and-opening-the-model-yourself).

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

## Testing and opening the model yourself

A `.glb` is a standard glTF 2.0 file. You do not need Home Assistant or the card to open it — any glTF tool can. That gives you a second, independent look at what the generator produced, next to the check report.

### Open-source tools

| Tool | Kind | Licence | Good for |
| --- | --- | --- | --- |
| [Khronos glTF Validator](https://github.khronos.org/glTF-Validator) | Web page, drag and drop | Apache-2.0 | The reference check: is this a valid glTF file? Its README states that the page works completely in the browser without server-side processing |
| [glTF Viewer](https://gltf-viewer.donmccurdy.com/) | Web page, drag and drop | MIT | A quick look. It renders with three.js — the same loader the card uses — so what you see here is close to what the card will get |
| [three.js editor](https://threejs.org/editor/) | Web page, File → Import | MIT | The part tree with every node name, and each part's metadata in the "User data" field |
| [Khronos glTF Sample Viewer](https://github.khronos.org/glTF-Sample-Viewer-Release/) | Web page, drag and drop | Apache-2.0 | A second renderer, to rule out that something only looks right in three.js |
| [Blender](https://www.blender.org/) | Desktop application | GNU GPL | Measuring distances, moving doors on their hinge, inspecting metadata as custom properties |
| [F3D](https://f3d.app) | Desktop application | BSD-3-Clause | A fast local viewer when you only want to look |
| [glTF Transform CLI](https://gltf-transform.dev/cli) | Command line (Node.js) | MIT | Numbers: `inspect` lists scenes, meshes, materials, and sizes; `validate` runs the Khronos validator |

!!! note "Models with identifiers: prefer a local tool"
    For a model that carries entity, area, or floor identifiers, use Blender, F3D, or the command line. Of the web pages above, only the Khronos validator's README states that nothing leaves the browser; for the others that was not checked for this page.

### What to test

Work through these in order. The first three take a minute and catch most problems.

1. **Does it load?** Drop the file into the glTF Viewer. You should see your rooms from above at an angle, the right way up, with nothing missing and nothing far away from the rest.
2. **Is it valid?** Drop it into the Khronos glTF Validator, or run it locally:

    ```bash
    npx @gltf-transform/cli validate apartment.dwelling.glb
    ```

    The result should show no errors. The check report from the generator says the same thing if the validator was available when it ran; if the report says "not run", do this step yourself.
3. **Are the parts named?** Import the file in the three.js editor and open the outliner. You should find `home` at the top, one `floor_…` per storey below it, and under each floor its `room_…` and `wall_…` nodes, with `door_…` and `window_…` under their walls. Every name comes from a key in your description — if a room is missing here, it is missing in the description.
4. **Is the metadata there?** Select a part in the three.js editor and look at "User data", or select it in Blender and open the custom properties. A floor shows its `level` and `height`, a door its `motion`, a plant its `form`, `height`, and `spread`. If you gave identifiers, they appear here too.
5. **Do the dimensions match?** In Blender, measure a room you know. The model is in metres, and a room's inner faces are the dimensions you gave in the interview.
6. **Do doors and windows turn where they should?** In Blender or the three.js editor, select a door and rotate it about its vertical axis. It must swing around its hinge edge and into the room you named, without passing through the wall.
7. **Is it small enough?** Let the command line count:

    ```bash
    npx @gltf-transform/cli inspect apartment.dwelling.glb
    ```

    In the `MESHES` table the column `glPrimitives` is the triangle count per mesh. Compare triangles, materials, and file size with the budget of the model spec — at the time of writing 150 000 triangles, 50 materials, and 25 MB, all provisional. The check report lists the same quantities.

### What these tools cannot show

None of them knows Home Assistant. You see geometry, names, and metadata — not live state, not placed entities, not lowered walls or the floor switcher. A model that passes every test above is a correct file; whether the dashboard feels right is decided in the card.

If a test fails, do not repair the `.glb`. Correct the description — or resume the interview — and regenerate.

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
