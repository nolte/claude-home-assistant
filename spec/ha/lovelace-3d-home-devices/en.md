# HA Dashboard: 3D Home Devices (Household Elements and Their Entities)

Status: draft

## Context

The 3D home view shows entities where they physically are. Its neighbouring specs define the pieces: `ha/lovelace-3d-home-model` gives a model anchors with a `suggest` domain, furniture, doors, windows, and covers; `ha/lovelace-3d-home-description` records them; `ha/lovelace-3d-home-model-generation` has an interview ask for them; `ha/lovelace-3d-home-view` turns every node that carries an entity into a placement. None of them says **which household things a dwelling typically contains and which entities belong to each of them**. Without that, the interview asks "which devices do you have?" with nothing to go by, and two authors bind the same radiator in two different ways.

This spec is that catalogue: for each typical household element — a radiator, a television, a speaker, a socket, a washing machine — it names the model element that stands for it, the entity that typically represents it in Home Assistant, the further entities that usually come with it, and the representation the view should use.

Where the content comes from: the entity domains, device classes, and states named here were read from the Home Assistant developer documentation, entity pages under `docs/core/entity/`, at commit `50b5188989` (2026-10-16), retrieved 2026-12-26 (`[R1]`); the stored values of the device classes — the lower-case spelling used throughout, such as `carbon_monoxide` for the member `BinarySensorDeviceClass.CO` — were read from the integration pages of the user documentation at commit `f13a3239a5` (2026-12-25) (`[R2]`). What is **not** an upstream fact is the pairing of a household element with its entities: Home Assistant has no entity domain for a washing machine, a refrigerator, or a radiator; which entities a real product exposes is decided by its integration. The "typical" columns are this spec's judgement. They were not checked against a survey of integrations or against real installations — an inventory of the entities that the common integrations create per product class would settle them and was not made, because it means reading each integration's platform code.

Boundaries: how an anchor, a piece of furniture, or an opening is stored belongs to `ha/lovelace-3d-home-description` and `ha/lovelace-3d-home-model`; the representation kinds and the implicit placement rule belong to `ha/lovelace-3d-home-view` §D; plants belong to `ha/lovelace-3d-home-model-generation`. This spec adds no key to any of those formats.

Readers: the author of the interview skill, the author of the card, and users who want to know what to bind where.

Quality scale marker: the catalogue is **not part of the HA quality scale**.

## Goals

- Give the interview a fixed list of household elements to ask about, grouped so that a user answers per group and not per device
- Name for every element the entity that typically stands for it, by domain and — where Home Assistant has one — device class
- Name the further entities that usually accompany an element, so they are bound together instead of scattered as separate markers
- Recommend one representation per element, so the same thing looks the same in every dashboard
- Keep upstream facts and this spec's own judgement visibly apart

## Non-Goals

- A list of products, brands, or integrations
- A promise that a real device exposes the entities named here — the catalogue says what is typical, the user's instance says what exists
- New keys in the description format, the model, or the card configuration
- Icons, 3D shapes, or colours per element — appearance belongs to the generator and the card
- Plants and garden beds, which `ha/lovelace-3d-home-model-generation` covers
- Entities without a place in the dwelling: persons, device trackers, calendars, updates, helpers

## Requirements

### A. What the catalogue is

- **MUST** be read as a list of **suggestions**: an entry says which entities an element typically has; it never asserts that a given instance has them
- **MUST NOT** be used to derive, complete, or guess an `entity_id` — identifiers come from the user (`ha/lovelace-3d-home-model-generation` §C)
- **MUST** name entity domains, device classes, and states exactly as the Home Assistant documentation does — a device class by its stored value [R2] — and **MUST NOT** name a device class the documentation does not list for the domain [R1]
- **MUST** mark an element whose typical entities are an integration's choice rather than a dedicated Home Assistant domain — these are the entries with the note "no domain of its own" in §C
- **MAY** be extended by an element that is missing; an addition follows §B and is checked against the upstream documentation as `ha/upstream-docs-verification` requires

### B. Shape of an entry

Every entry in §C has these five parts:

| Part | Meaning |
| --- | --- |
| Element | The household thing as a user names it |
| In the model | The model element that stands for it and where it typically sits: an `anchor` with its parent, a piece of furniture of a type from `ha/lovelace-3d-home-description` §G, or an opening |
| Primary entity | The one entity that represents the element: domain, and device class in parentheses where one exists. The anchor's `suggest` is this domain |
| Further entities | Entities that typically accompany the element, as domain (device class) |
| Representation | The placement kind of `ha/lovelace-3d-home-view` §D recommended for the primary entity, and the state it shows |

- **MUST** give every entry exactly one primary entity; an element that is two things in Home Assistant (a socket that switches and measures) names the one the user acts on as primary
- **MUST** choose the representation from the kinds `marker`, `label`, `light`, `object`, and `zone` and **MUST NOT** contradict the implicit placement rule of `ha/lovelace-3d-home-view` §D — where the recommendation differs from the implicit kind, the configuration states the placement explicitly

### C. Catalogue

**Heating and climate**

| Element | In the model | Primary entity | Further entities | Representation |
| --- | --- | --- | --- | --- |
| Radiator with thermostat | `anchor` on a wall, typically under a window | `climate` | `sensor` (`temperature`), `sensor` (`battery`), `binary_sensor` (`window`) of the window above | `label`: current temperature, coloured by `hvac_action` |
| Underfloor heating | the room itself; `anchor` on the room for the wall thermostat | `climate` | `sensor` (`temperature`), `sensor` (`humidity`) | `zone`: tint of the room's slab by `hvac_action` |
| Air conditioner | `anchor` high on a wall | `climate` | `sensor` (`temperature`), `sensor` (`power`) | `marker`, coloured by `hvac_action` |
| Fan, ceiling fan | `anchor` on the room or at the ceiling | `fan` | — | `marker`: on, off |
| Humidifier, dehumidifier | `anchor` on the room | `humidifier` (`humidifier`, `dehumidifier`) | `sensor` (`humidity`) | `marker`: on, off |
| Water heater, boiler | furniture `appliance` | `water_heater` | `sensor` (`temperature`), `sensor` (`energy`) | `label`: current temperature |
| Room climate sensor | `anchor` on a wall at breathing height | `sensor` (`temperature`) | `sensor` (`humidity`), `sensor` (`carbon_dioxide`), `sensor` (`battery`) | `label`: value |

**Light and power**

| Element | In the model | Primary entity | Further entities | Representation |
| --- | --- | --- | --- | --- |
| Ceiling light, wall light | `anchor` at the ceiling or on a wall | `light` | — | `light`: on, off, brightness, colour |
| Standing lamp, table lamp | `anchor` on the room or on furniture | `light`, or `switch` (`outlet`) for a lamp on a switched socket | — | `light` |
| Socket | `anchor` on a wall | `switch` (`outlet`) | `sensor` (`power`), `sensor` (`energy`) | `marker`: on, off |
| Wall switch, push button | `anchor` on a wall beside a door | `event` (`button`), or `switch` (`switch`) | `sensor` (`battery`) | `marker` |
| Electricity meter | `anchor` on a wall | `sensor` (`energy`) | `sensor` (`power`) | `label`: value |

**Doors, windows, and shading**

| Element | In the model | Primary entity | Further entities | Representation |
| --- | --- | --- | --- | --- |
| Door with contact | the `door` opening | `binary_sensor` (`door`) | `sensor` (`battery`) | `object`: the leaf moves |
| Window with contact | the `window` opening | `binary_sensor` (`window`) | `sensor` (`battery`) | `object`: the sash moves |
| Roller shutter, blind, shade, curtain, awning | the `cover` of an opening | `cover` (`shutter`, `blind`, `shade`, `curtain`, `awning`) | — | `object`: follows the position |
| Garage door, gate | the `door` opening or the garden's gate | `cover` (`garage`, `gate`) | `binary_sensor` (`garage_door`) | `object`: follows the position |
| Door lock | `anchor` on the `door` opening | `lock` | `binary_sensor` (`door`), `sensor` (`battery`) | `marker`: locked, unlocked, jammed |
| Doorbell | `anchor` on a wall beside the entrance door | `event` (`doorbell`) | `camera` | `marker` |

**Entertainment**

| Element | In the model | Primary entity | Further entities | Representation |
| --- | --- | --- | --- | --- |
| Television | `anchor` on a wall or on furniture `shelf` | `media_player` (`tv`) | `switch` (`outlet`), `sensor` (`power`) | `marker`: off, idle, playing, paused |
| Speaker, music system | `anchor` on the room or on furniture | `media_player` (`speaker`) | — | `marker`: off, idle, playing, paused |
| Audio-video receiver | `anchor` on furniture `shelf` | `media_player` (`receiver`) | — | `marker`: off, idle, playing, paused |

**Household appliances**

| Element | In the model | Primary entity | Further entities | Representation |
| --- | --- | --- | --- | --- |
| Washing machine, tumble dryer, dishwasher | furniture `appliance` | `sensor` (`enum`) for the programme state — no domain of its own | `binary_sensor` (`running`), `binary_sensor` (`door`), `sensor` (`timestamp` or `duration`) for the end, `sensor` (`power`), `sensor` (`energy`) | `marker`: idle, running, finished |
| Refrigerator, freezer | furniture `appliance` | `sensor` (`temperature`) — no domain of its own | `binary_sensor` (`door`), `binary_sensor` (`problem`) | `label`: temperature |
| Oven, hob | furniture `appliance` or `counter` | `sensor` (`temperature`) — no domain of its own | `binary_sensor` (`running`), `sensor` (`power`) | `marker`: off, running |
| Coffee machine and other small appliances on a switched socket | `anchor` on furniture `counter` | `switch` (`outlet`) — no domain of its own | `sensor` (`power`) | `marker`: on, off |
| Robot vacuum | `anchor` on the room at its dock | `vacuum` | `sensor` (`battery`) | `marker`: docked, cleaning, returning, error |

**Safety and presence**

| Element | In the model | Primary entity | Further entities | Representation |
| --- | --- | --- | --- | --- |
| Smoke detector | `anchor` at the ceiling | `binary_sensor` (`smoke`) | `sensor` (`battery`), `binary_sensor` (`tamper`) | `marker`, shown prominently when `on` |
| Carbon monoxide or gas detector | `anchor` on a wall or at the ceiling | `binary_sensor` (`carbon_monoxide`, `gas`) | `sensor` (`battery`) | `marker`, shown prominently when `on` |
| Water leak sensor | `anchor` on the room at floor level | `binary_sensor` (`moisture`) | `sensor` (`battery`) | `marker`, shown prominently when `on` |
| Motion detector | `anchor` high on a wall or at the ceiling | `binary_sensor` (`motion`) | `sensor` (`illuminance`), `sensor` (`battery`) | `marker` |
| Presence or occupancy sensor | `anchor` at the ceiling | `binary_sensor` (`occupancy`, `presence`) | `sensor` (`illuminance`) | `zone`: tint of the room's slab while occupied |
| Camera | `anchor` high on a wall | `camera` | `binary_sensor` (`motion`) | `marker`; tap opens the picture |
| Siren | `anchor` on a wall | `siren` | — | `marker`, shown prominently when `on` |
| Alarm control panel | `anchor` on a wall beside the entrance door | `alarm_control_panel` | — | `marker`: disarmed, armed, triggered |

**Water and garden**

| Element | In the model | Primary entity | Further entities | Representation |
| --- | --- | --- | --- | --- |
| Main water valve, garden tap, irrigation valve | `anchor` on a wall or on a garden zone | `valve` (`water`) | `sensor` (`volume_flow_rate`), `sensor` (`water`) | `marker`: open, closed |
| Soil moisture sensor | `anchor` on a bed, a plant, or a garden zone | `sensor` (`moisture`) | `sensor` (`temperature`), `sensor` (`battery`) | `label`: value |
| Robotic lawn mower | `anchor` on a garden zone at its dock | `lawn_mower` | `sensor` (`battery`) | `marker`: docked, mowing, returning, error |
| Weather station | `anchor` on a garden zone or on a balcony | `sensor` (`temperature`) | `sensor` (`humidity`), `sensor` (`wind_speed`), `sensor` (`precipitation`), `sensor` (`illuminance`) | `label`: value |

- **MUST** treat the tables above as the complete catalogue of this revision; anything else is described as an `anchor` whose `suggest` is the domain of the entity the user names

### D. Use in the interview

- **MUST** ask about household elements **by group** in the order of §C, one question per group and room — "is there heating in this room, and of which kind?" — and **MUST NOT** walk the catalogue element by element
- **MUST** skip a group the user said they do not have in Home Assistant for the rest of the interview
- **MUST** record an element as the model element its entry names: an `anchor` with `suggest` set to the domain of the primary entity, parented to the room, wall, opening, or furniture the entry gives; a standing appliance as furniture of the named type with an `anchor` parented to it
- **MUST** place an element where the user says it is; the position in the entry ("under a window", "at the ceiling") is a default the interview proposes and marks as assumed (`ha/lovelace-3d-home-description`, `assumed`) when the user gives none
- **MUST** ask for identifiers in the `bindings` step only, and for an element with further entities ask for the primary entity first; further entities are optional
- **MUST NOT** create an anchor for a further entity that shares its place with the primary one — one element is one anchor

### E. Use in the view

- **SHOULD** use the representation of the entry when the configuration states a placement for the element
- **SHOULD** show the further entities of an element through the primary placement — in its tooltip, its label, or the more-info dialog of the primary entity — rather than as markers of their own at the same point
- **MUST** show a safety entry "prominently when `on`" in a way that does not depend on colour alone, as `ha/lovelace-3d-home-view` §J requires for state

## Acceptance Criteria

- [ ] An entry is a suggestion and is never used to derive or guess an `entity_id` (§A)
- [ ] Every domain, device class, and state in the catalogue appears in the Home Assistant documentation for that domain, device classes by their stored value (§A)
- [ ] Elements without a dedicated Home Assistant domain are marked "no domain of its own" (§A, §C)
- [ ] Every entry has the five parts of §B and exactly one primary entity (§B)
- [ ] Every representation is one of the placement kinds of `ha/lovelace-3d-home-view` §D (§B)
- [ ] The catalogue covers heating and climate, light and power, doors, windows and shading, entertainment, household appliances, safety and presence, and water and garden (§C)
- [ ] The interview asks by group and room, skips groups the user does not have, and records each element as the model element its entry names (§D)
- [ ] A position taken from an entry rather than from the user is marked as assumed (§D)
- [ ] One element yields one anchor; further entities get no anchor of their own at the same place (§D)
- [ ] Further entities are shown through the primary placement, and safety states do not rely on colour alone (§E)

## References

- Sources retrieved 2026-12-26.
- [R1] Home Assistant Developer Docs — entity pages `docs/core/entity/` at commit `50b5188989` (2026-10-16): `alarm-control-panel`, `binary-sensor`, `camera`, `climate`, `cover`, `event`, `fan`, `humidifier`, `lawn-mower`, `light`, `lock`, `media-player`, `sensor`, `siren`, `switch`, `vacuum`, `valve`, `water-heater` (domains, device classes, states) (P): <https://developers.home-assistant.io/docs/core/entity/>
- [R2] Home Assistant — integration pages `source/_integrations/` at commit `f13a3239a5` (2026-12-25): `binary_sensor`, `cover`, `event`, `humidifier`, `media_player`, `sensor`, `switch`, `valve` (stored values of the device classes) (P): <https://www.home-assistant.io/integrations/>
- `ha/lovelace-3d-home-description`
- `ha/lovelace-3d-home-model`
- `ha/lovelace-3d-home-model-generation`
- `ha/lovelace-3d-home-view`
- `ha/upstream-docs-verification`

## Open Questions

- **Typical entities are unverified**: The pairing of elements and entities is this spec's judgement (see Context). It becomes established by reading what the common integrations create per product class; until then an entry may name entities a real device does not have, or miss ones it has.
- **The model does not record the element**: An anchor stores only `suggest`, a domain. That a `climate` anchor is a radiator and not an air conditioner is lost after the interview, so neither the generator nor the card can pick an icon or a shape per element. A key that names the catalogue entry would need changes to `ha/lovelace-3d-home-description`, `ha/lovelace-3d-home-model`, and the generator; not decided.
- **Machine-readable catalogue**: The catalogue exists as tables in this spec only. Whether the interview skill and the card read it from a data file, and where that file lives, is undecided.
- **Shapes for devices**: The furniture types have no television, radiator, or speaker; such elements are anchors without geometry. Whether the generator should draw them is open.
- **Energy and network equipment**: Photovoltaic inverters, home batteries, wall boxes, routers, and access points are not in the catalogue. They were left out to keep the first revision to what stands in rooms; not investigated.
