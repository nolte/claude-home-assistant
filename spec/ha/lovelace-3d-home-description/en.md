# HA Dashboard: 3D Home Description (Source Format for Model Generation)

Status: draft

## Context

`ha/lovelace-3d-home-model-generation` describes a skill that interviews a user about their dwelling and garden and a generator that writes the `.glb` files of `ha/lovelace-3d-home-model`. Between the two sits one document: the **description**. The interview writes it, the user can read and correct it, and the generator reads nothing else. Whatever the generator needs to know must therefore be in it, and whatever is in it must mean exactly one thing.

This spec defines that document: its file form, its coordinate conventions, every element and key, the values that apply when a key is absent, how assumptions and interview progress are recorded, the rules that make a description valid, and how each element maps to nodes of the model. It replaces the short format sketch that the first draft of `ha/lovelace-3d-home-model-generation` carried in its §B.

Where the content comes from: the target vocabulary — roles, metadata keys, plant forms, bed types, surfaces, the name pattern — is `ha/lovelace-3d-home-model`. The choice of JSON as the file form follows from the generator rule "nothing beyond the standard library of its runtime" (`ha/lovelace-3d-home-model-generation` §D): on the machine this draft was written on, Python 3.14 imports `json` and `tomllib` from its standard library, while the installed YAML module resolves to a third-party package directory (observed 2026-12-25 with `python3 -c "import yaml; print(yaml.__file__)"`). Everything else — the element set, the way openings are located, the wall derivation, the naming of derived walls, the default dimensions — is a **design decision of this spec**. No description of a real dwelling has been written in this format and no generator has read one, so the format is unproven.

Boundaries: how the interview asks belongs to `ha/lovelace-3d-home-model-generation` §C, how the generator builds geometry to its §D. What the resulting file looks like belongs to `ha/lovelace-3d-home-model`. This spec owns the document in between and nothing else.

Readers: the author of the interview skill, the author of the generator and its schema, and users who edit a description by hand.

Quality scale marker: the description format is **not part of the HA quality scale**.

## Goals

- One document that holds everything the generator needs — no second input, no value taken from the conversation
- A form a user can read and correct without a tool: plain keys, metres, the dimensions a tape measure gives
- Exactly one meaning per document: the same description always yields the same model
- Stable identity: an element keeps its key, and so its node name, across every regeneration
- Honest numbers: every value that was not measured is marked as such
- Resumable capture: the document itself shows how far the interview got

## Non-Goals

- The interview and the generator — `ha/lovelace-3d-home-model-generation`
- The structure of the generated `.glb` — `ha/lovelace-3d-home-model`
- A general building or CAD exchange format; no import from or export to IFC, DXF, or similar
- Curved walls, sloped ceilings and roofs, terrain relief, and split levels — not expressible in this version
- Appearance beyond a surface kind: colours, textures, and furniture styles are the generator's
- Card configuration: placements, views, and layers stay in `ha/lovelace-3d-home-view`

## Requirements

### A. Document

- **MUST** be one JSON document per model kind, UTF-8 without byte-order mark, named `<name>.dwelling.json` or `<name>.garden.json`; a dwelling and its garden are two documents
- **MUST** be a JSON object whose keys are exactly those this spec defines; a consumer rejects an unknown key instead of ignoring it, so a typing error never silently drops a value
- **MUST** carry `schema_version` (integer, `1` for this spec); a consumer rejects a version it does not know
- **MUST** use English keys and enumeration values; `name`, `label`, `species`, `origin`, and `note` are free text in the user's language
- **MUST** be self-contained: no references to other files, no includes, no values to be supplied at generation time
- **MUST** be expressible as a JSON Schema, and every rule of this spec that a schema cannot express (geometry, references between elements) is listed in §K
- **MAY** carry `note` (string) on the document and on every element; consumers ignore it. It takes the place of comments, which JSON does not have

### B. Units, frame, and keys

- **MUST** give every length in metres and every angle in degrees, as JSON numbers with at most three decimal places — one millimetre is the resolution of the format, and all comparisons in this spec are exact at that resolution
- **MUST** use the coordinate frame of `ha/lovelace-3d-home-model` §B: `+Y` up, the origin at the fixed point named in `origin`, at the finished floor of the floor with `level: 0`; `north_offset_deg` is the compass bearing of the `-Z` axis
- **MUST** write a plan position as `[x, z]` in the frame of the document and a spatial position as `[x, y, z]`; which one a key takes, and relative to what, is stated per element
- **MUST** identify every element by `key`, matching `^[a-z][a-z0-9_]*$`, unique within its collection, not ending in `_mesh`, and not ending in `_` followed by digits — the key becomes part of a node name, and those endings collide with names the loader or the generator produces (`ha/lovelace-3d-home-model` §D)
- **MUST NOT** change or reuse a key once a model generated from the document was handed over; an element that is removed takes its key with it
- **MUST** refer to another element by its key; a reference to a key that does not exist makes the document invalid

### C. Top level

| Key | Type | Required | Meaning |
| --- | --- | --- | --- |
| `schema_version` | integer | yes | `1` |
| `kind` | `dwelling` \| `garden` | yes | Which model the document describes |
| `name` | string | yes | Display name |
| `origin` | string | yes | The fixed reference point in words |
| `north_offset_deg` | number | no | Compass bearing of `-Z`; absent means unknown |
| `defaults` | object | no | Overrides of the default dimensions (§J) |
| `floors` | array | yes | At least one (§D) |
| `rooms` | array | yes | Rooms of a dwelling, zones of a garden (§D) |
| `walls` | array | no | Explicit walls, fences, hedges (§E) |
| `openings` | array | no | Doors, windows, gates, passages (§F) |
| `stairs` | array | no | §G |
| `furniture` | array | no | §G |
| `beds` | array | no | §H |
| `plants` | array | no | §H |
| `anchors` | array | no | §H |
| `dwelling` | object | garden only, optional | Where the dwelling stands on the plot (§I) |
| `assumed` | object | yes, may be empty | Values that were not measured (§J) |
| `progress` | object | no | State of the interview (§J) |
| `note` | string | no | Free text |

### D. Floors and rooms

**Floor**

| Key | Type | Required | Meaning |
| --- | --- | --- | --- |
| `key`, `name` | string | yes | Identity and display name |
| `level` | integer | yes | Order of the storeys; exactly one floor of a dwelling has `0`; a garden's ground has `0` |
| `elevation` | number | yes | Finished floor above the origin; `0` for level `0` |
| `height` | number | no | Clear height of the storey; default from §J |
| `floor_id` | string | no | Home Assistant floor identifier (§J) |

**Room** — a room of a dwelling or a zone of a garden

| Key | Type | Required | Meaning |
| --- | --- | --- | --- |
| `key`, `name` | string | yes | Identity and display name |
| `floor` | floor key | yes | The floor it lies on |
| `outline` | array of `[x, z]` | yes | Corner points in order, at least three |
| `height` | number | no | Clear height of this room, where it differs from the floor's |
| `surface` | surface kind | no | One of the `surface` values of `ha/lovelace-3d-home-model` §E; default `floor` in a dwelling; required in a garden |
| `ceiling` | boolean | no | Whether a ceiling is generated; default `true` in a dwelling; not allowed in a garden |
| `elevation` | number | no | Vertical offset of the surface against its floor; default `0` |
| `area_id` | string | no | Home Assistant area identifier (§J) |

- **MUST** take `outline` as the room's **inner faces**: the clear dimensions between finished walls. The points may run in either direction; the last point is joined to the first; edge `n` runs from point `n` to point `n + 1`, counted from `0`
- **MUST** keep an outline free of self-crossings, repeated points, and three consecutive points on one line
- **MUST NOT** let two rooms of one floor overlap
- **MUST**, in a garden, let zones meet edge to edge without a gap where they adjoin

### E. Walls

- **MUST** derive the walls of a **dwelling** from the room outlines, edge by edge: where an edge faces a parallel edge of another room of the same floor at a distance of no more than `max_wall_thickness`, the part where both overlap is an **interior wall** filling exactly that gap; every other part of an edge is an **exterior wall** of the thickness `exterior_wall`, standing outward from the edge
- **MUST** give a derived wall the height of the tallest room it bounds
- **MUST** split a derived wall where the wall on its other side changes and at every corner, and key each resulting segment `<room>_e<edge><letter>` — the room, the edge index, and `a`, `b`, … along the edge's direction. A wall between two rooms belongs to the room that comes first in `rooms`
- **MUST NOT** derive walls in a **garden**; every fence, hedge, and garden wall is an explicit entry

**Wall** — an explicit wall

| Key | Type | Required | Meaning |
| --- | --- | --- | --- |
| `key` | string | yes | Must not have the form of a derived wall key |
| `floor` | floor key | yes | The floor it stands on |
| `from`, `to` | `[x, z]` | yes | Ends of its centre line |
| `thickness`, `height` | number | no | Defaults from §J, by `look` |
| `look` | `wall` \| `fence` \| `hedge` | no | Default `wall` |
| `exterior` | boolean | no | Default `false` in a dwelling, `true` in a garden |
| `replaces` | derived wall key | no | The derived wall this entry stands in for |

- **MAY**, in a dwelling, use an explicit wall for what the outlines cannot say: a free-standing partition, a half-height wall, a wall of another thickness. With `replaces`, the derived wall is dropped and openings that referred to it move to the explicit wall
- **MUST NOT** let an explicit wall cross a room's interior unless that is intended as a partition inside the room; it never changes a room's outline

### F. Openings

| Key | Type | Required | Meaning |
| --- | --- | --- | --- |
| `key` | string | yes | Identity |
| `type` | `door` \| `window` \| `gate` \| `passage` | yes | A passage is an opening without a leaf |
| `room`, `edge` | room key, integer | one of the two forms | The outline edge the opening lies on |
| `wall` | wall key | one of the two forms | The explicit wall the opening lies on |
| `offset` | number | yes | Distance along the edge or wall, from its start, to the **centre** of the opening |
| `width`, `height` | number | no | Defaults from §J, by `type`; a passage without `height` reaches the top of the wall |
| `sill` | number | no | Lower edge above the finished floor; default `0`, for a window from §J |
| `operation` | `hinged` \| `sliding` \| `fixed` | no | Default `hinged` for a door and a gate, `fixed` for a window; not allowed on a passage |
| `opens_into` | room key \| `outside` | no | The side the leaf swings or slides to; default: the room named in `room` |
| `hinge` | `left` \| `right` | no | The hinged side, seen from the side named in `opens_into`, facing the opening; default `left` |
| `cover` | object `{ side, entity_id }` | no | A blind or shutter; `side` is `inside` or `outside`, default `outside` |
| `entity_id` | string | no | The entity that reports or drives the opening (§J) |

- **MUST** locate an opening by exactly one of the two forms — `room` with `edge`, or `wall` — never by coordinates, so the opening stays on its wall when a dimension is corrected
- **MUST** fit the opening into its edge or wall: `offset` minus and plus half the `width` lie within its length, `sill` plus `height` does not exceed the wall's height, and no two openings of one wall overlap
- **MUST**, where an edge is split into several derived walls, place the opening in the segment that contains its centre; an opening that straddles two segments makes the document invalid

### G. Stairs and furniture

**Stair**

| Key | Type | Required | Meaning |
| --- | --- | --- | --- |
| `key` | string | yes | Identity |
| `from`, `to` | floor key | yes | Lower and upper floor |
| `at` | `[x, z]` | yes | Centre of its foot edge |
| `size` | `[width, run]` | yes | Width and horizontal length |
| `rotation_deg` | number | no | Direction of ascent about `+Y`; `0` ascends toward `-Z` |

- **MUST** describe a straight flight; the opening in the upper floor is the rectangle the flight covers. Winding and spiral stairs are approximated by their bounding flight and recorded under `assumed`

**Furniture**

| Key | Type | Required | Meaning |
| --- | --- | --- | --- |
| `key` | string | yes | Identity |
| `room` | room key | yes | The room it stands in |
| `type` | furniture type | yes | `sofa`, `table`, `chair`, `bedstead`, `wardrobe`, `shelf`, `counter`, `appliance`, `desk`, `bathtub`, `shower`, `toilet`, `basin`, `shed`, `box` |
| `at` | `[x, z]` | yes | Centre of its base, in the frame of the document |
| `size` | `[width, height, depth]` | yes | Outer dimensions |
| `rotation_deg` | number | no | About `+Y`; default `0` |
| `label` | string | no | Display name |

- **MUST** use `box` for anything the catalogue lacks; the description never names a shape the generator does not have

### H. Beds, plants, and anchors

**Bed**

| Key | Type | Required | Meaning |
| --- | --- | --- | --- |
| `key` | string | yes | Identity |
| `room` | room key | yes | The room or zone it stands in |
| `bed_type` | bed type | yes | One of the `bed_type` values of `ha/lovelace-3d-home-model` §E |
| `at` | `[x, z]` | yes | Centre of its base |
| `size` | `[width, height, depth]` | yes | Outer dimensions; `height` `0` for a bed level with the ground |
| `base` | number | no | Height of its base above the room's surface — a windowsill, a shelf; default `0` |
| `rotation_deg` | number | no | About `+Y`; default `0` |
| `label`, `entity_id` | string | no | Display name; the entity that stands for the bed (§J) |

**Plant**

| Key | Type | Required | Meaning |
| --- | --- | --- | --- |
| `key` | string | yes | Identity |
| `room` or `bed` | key | exactly one | Where it grows |
| `form` | plant form | yes | One of the `form` values of `ha/lovelace-3d-home-model` §E |
| `height`, `spread` | number | yes | Size of one plant as it is to be shown |
| `at` | `[x, z]` | yes | With `room`: in the frame of the document. With `bed`: relative to the bed's centre, in the bed's rotated frame |
| `count` | integer | no | Number of equal plants; default `1` |
| `spacing` | number | no | Distance between neighbours; default `spread` |
| `rotation_deg` | number | no | Direction of the row; default `0` |
| `label`, `species`, `entity_id` | string | no | Display name; species as free text; the entity that stands for the plant (§J) |

- **MUST** read `count` greater than `1` as one element: a single row of equal plants, centred on `at`, running along the local `X` axis turned by `rotation_deg`. Plants that are told apart in Home Assistant are separate elements
- **MUST** keep a plant that grows in a bed within the bed's base

**Anchor**

| Key | Type | Required | Meaning |
| --- | --- | --- | --- |
| `key` | string | yes | Identity |
| `parent` | object `{ collection, key }` | yes | The element it belongs to — a room, wall, opening, furniture, bed, or plant |
| `at` | `[x, y, z]` | yes | Relative to the parent's origin as `ha/lovelace-3d-home-model` §F defines it; for a room, in the frame of the document with `y` above the room's surface |
| `suggest` | string | no | The entity domain the point is meant for |
| `entity_id` | string | no | §J |

### I. Garden

- **MUST**, in a document of kind `garden`, describe the plot as zones: each part the user tells apart is a room with `surface`; the zones together are the plot
- **MUST** leave the dwelling's footprint uncovered by zones where the garden belongs to a dwelling

**`dwelling`**

| Key | Type | Required | Meaning |
| --- | --- | --- | --- |
| `position` | `[x, y, z]` | yes | The dwelling's origin in the garden's frame |
| `rotation_deg` | number | yes | The dwelling's rotation about `+Y` |
| `footprint` | array of `[x, z]` | no | Outer outline of the dwelling in the garden's frame |

- **MUST**, where `footprint` is given, keep every zone outside it
- **MUST** give `north_offset_deg` in both documents so that they agree once `dwelling` is applied, or in neither

### J. Defaults, assumptions, bindings, progress

**Default dimensions** — keys of `defaults`, with the value that applies when the key is absent:

| Key | Value | Applies to |
| --- | --- | --- |
| `storey_height` | 2.50 | `floor.height` |
| `interior_wall` | 0.12 | Explicit walls with `look: wall` in a dwelling |
| `exterior_wall` | 0.30 | Derived exterior walls |
| `max_wall_thickness` | 0.60 | The wall derivation of §E |
| `door_width`, `door_height` | 0.90, 2.00 | Doors and passages |
| `window_width`, `window_height`, `window_sill` | 1.20, 1.20, 0.90 | Windows |
| `gate_width` | 1.00 | Gates; a gate's height is its wall's |
| `fence_height`, `fence_thickness` | 1.20, 0.05 | Walls with `look: fence` |
| `hedge_height`, `hedge_thickness` | 1.80, 0.60 | Walls with `look: hedge` |
| `garden_wall_height`, `garden_wall_thickness` | 1.00, 0.24 | Walls with `look: wall` in a garden |

- **MUST** treat these as design defaults of this spec — plausible values, not measurements and not building standards
- **MUST** resolve an absent value in this order: the element's own key, then `defaults`, then the table

**`assumed`** — an object whose keys are paths and whose values are `default` or `estimate`:

- **MUST** write a path as `<collection>.<key>.<field>` (`floors.ground.height`, `openings.living_south.width`), or `defaults.<field>` for an overridden default that is itself a guess
- **MUST** list with `default` every dimension the interview left to §J although the user was asked, and with `estimate` every value the user gave as approximate; a value that is neither listed nor absent counts as measured
- **MUST NOT** list a path that does not resolve to a value of the document

**Bindings** — `floor_id`, `area_id`, and `entity_id`:

- **MUST** be optional everywhere; a document without any is complete and yields a model of the level `structured`
- **MUST** be copied unchanged into the model's `extras.ha`; the format does not check them against a Home Assistant instance
- **MUST** carry the same caution as the model: a document with identifiers reveals which entities exist and where, and is to be kept as private as the model generated from it

**`progress`** — written by the interview, ignored by the generator:

| Key | Type | Meaning |
| --- | --- | --- |
| `language` | string | Language tag of the interview |
| `steps` | object: step → `open` \| `confirmed` | Steps of `ha/lovelace-3d-home-model-generation` §C; a step that is absent was not reached |
| `plans_confirmed` | array of floor keys | Floors whose plan drawing the user confirmed |

- **MUST** use these step names: for a dwelling `scope`, `reference`, `floors`, `rooms`, `heights`, `openings`, `stairs`, `furniture`, `plants`, `anchors`, `bindings`; for a garden `scope`, `plot`, `dwelling`, `zones`, `boundaries`, `plants`, `anchors`, `outbuildings`, `bindings`
- **MUST** remove a floor from `plans_confirmed` when a room, wall, or opening of that floor changes

### K. Validity and mapping to the model

- **MUST** count a document as valid only when it satisfies the schema and these rules, which a schema cannot express: references resolve (§B); keys are unique and well-formed (§B); outlines are well-formed and rooms do not overlap (§D); explicit wall keys do not look derived and `replaces` names a wall that the outlines produce (§E); openings fit and do not overlap (§F); plants lie within their bed (§H); zones stay off the footprint (§I); `assumed` paths resolve (§J)
- **MUST** have every violation reported with the collection, the key, and the field concerned
- **MUST** map elements to nodes of `ha/lovelace-3d-home-model` as follows, so a key fixes the node name:

| Element | Nodes |
| --- | --- |
| floor `k` | `floor_k` |
| room `k` | `room_k`, `slab_k`, and `ceiling_k` where a ceiling is generated |
| derived wall of room `r`, edge `n`, segment `a` | `wall_r_ena` — for example `wall_living_e1a` |
| explicit wall `k` | `wall_k` |
| opening `k` | `door_k` for a door or gate, `window_k` for a window, no node for a passage; `cover_k` for its cover |
| stair `k`, furniture `k`, bed `k`, plant `k`, anchor `k` | `stair_k`, `furn_k`, `bed_k`, `plant_k`, `anchor_k` |

- **MUST** put `kind`, `origin`, `north_offset_deg`, and, in a garden, `dwelling.position` and `dwelling.rotation_deg` into the model's `asset.extras.ha_home`; `name`, `note`, `assumed`, and `progress` stay in the description

An illustrative description of a dwelling (shortened):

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

Read with the rules above: the two rooms face each other at 0.12 m, so edge 1 of `living` becomes the interior wall `wall_living_e1a`, which carries `door_living_kitchen`; the other edges become exterior walls 0.30 m thick, which puts the outer north-west corner at the origin.

## Acceptance Criteria

These criteria roll several requirements together; every requirement above stays normative on its own.

- [ ] A description is one self-contained JSON document per kind with `schema_version`, and a document with an unknown key or version is rejected (§A)
- [ ] All lengths are metres with at most three decimals, positions use the model's frame, and every key matches the pattern, is unique in its collection, and avoids the reserved endings (§B)
- [ ] The top level, and every element, uses exactly the keys of §C–§I with their types and required marks (§C–§I)
- [ ] Room outlines are inner faces, well-formed, and non-overlapping (§D)
- [ ] Dwelling walls follow from the outlines with deterministic keys; garden walls are explicit only; an explicit wall can replace a derived one (§E)
- [ ] Every opening is located by edge or wall plus offset, fits, and overlaps no other (§F)
- [ ] Stairs are straight flights; furniture uses a catalogue type or `box` (§G)
- [ ] Beds, plants, and anchors carry their required keys; a plant row is one element; plants in a bed stay within it (§H)
- [ ] A garden consists of zones with surfaces, states the dwelling's pose where it has one, and keeps zones off the footprint (§I)
- [ ] Absent dimensions resolve through `defaults` and the table; every value not measured is listed under `assumed` as `default` or `estimate` (§J)
- [ ] A document without identifiers is complete; identifiers pass unchanged into the model (§J)
- [ ] `progress` records the interview's steps and the confirmed plans, and the generator ignores it (§J)
- [ ] Validity covers the schema and the listed rules beyond it, and each violation names collection, key, and field (§K)
- [ ] Every element maps to the node names of §K, so regeneration keeps the names (§K)
- [ ] Quality scale marker: not part of the HA quality scale

## References

- Sources retrieved 2026-12-25.
- [R1] ECMA-404 — The JSON data interchange syntax (P): <https://ecma-international.org/publications-and-standards/standards/ecma-404/>
- [R2] JSON Schema — Draft 2020-12 (P): <https://json-schema.org/draft/2020-12>
- [R3] Observation for this spec, 2026-12-25, Python 3.14.6 — not kept in the repository: `import json, tomllib` succeeds from the standard library; `import yaml` resolves to a third-party package directory
- `ha/lovelace-3d-home-model`
- `ha/lovelace-3d-home-model-generation`
- `ha/lovelace-3d-home-view`

## Open Questions

- **Unproven format**: No real dwelling was described and no generator read a description. L-shaped rooms and angled walls follow from the rules; whether the wall derivation holds up where three or more rooms meet at different wall thicknesses was not worked through.
- **Stability of derived wall keys**: A derived wall is named after a room's edge index. Inserting a corner into an outline renumbers the edges behind it and so renames their walls and breaks card placements that refer to them. Whether edges need keys of their own was not decided.
- **JSON against readability**: JSON was chosen because every candidate runtime reads it without a dependency. It has no comments and is less pleasant to edit than YAML. Should the generator's runtime be settled and bring a YAML or TOML reader, the choice can be revisited; the data model would stay.
- **Schema file**: §A requires the format to be expressible as a JSON Schema. `scripts/home3d/description.schema.json` covers keys, types, enumerations, and required fields; the geometric and referential rules of §C–§K are checked by the validator in the same package, not by the schema.
- **Geometry outside this version**: Curved walls, sloped ceilings, terrain relief, split levels, winding stairs. Which of them real users need first is unknown.
- **Default dimensions**: The values of §J are plausible, not researched.
- **Units for other regions**: The format is metric. Whether the interview converts from feet and inches or the format should carry a unit was not considered.
