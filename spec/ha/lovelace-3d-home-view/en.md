# HA Dashboard: 3D Home View (Dollhouse Floor Plan as a Dashboard)

Status: draft

## Context

A list of tiles tells a user *what* a home reports; it does not tell them *where*. A spatial view — the home drawn as a three-dimensional dollhouse in the manner of a life-simulation game, with walls cut away, floors switchable, and every sensor, light, and switch sitting where it physically is — answers "which window is open" and "where is it warm" at a glance. This spec defines that artifact: a **3D home view** that renders a model of the dwelling, lets the user place entities **freely** in three-dimensional space, shows their live state, and is usable as a regular Home Assistant dashboard.

Home Assistant ships a native spatial card, the **picture-elements card**: a background image with elements positioned by CSS `left`/`top` percentages, movable in the card editor's preview. It is two-dimensional — one fixed camera baked into the image, positions bound to that image. A pre-rendered 3D image under picture elements looks three-dimensional but cannot rotate, cannot switch wall modes, and loses every placement when the image is re-rendered from a different angle. The 3D home view exists for the cases that outgrow it.

The artifact is a **custom Lovelace card** that renders a real-time scene. It is deliberately *not* a new kind of HA surface: it follows the custom-card contract, lives in a normal view, and consumes state through the data channels the frontend documents for cards.

Where the content comes from: the HA-side contracts (custom-card lifecycle, graphical editor, `config-changed`, sizing, panel view, picture-elements positioning, action configuration, `/local/` serving, resource registration, floor and area model, formatting helpers) were read from the official Home Assistant docs on 2026-12-25 and are cited as `[R1]`–`[R8]` and `[R15]`. The glTF coordinate conventions and the pointer-target sizes were read from the Khronos and W3C specifications on the same day (`[R9]`, `[R10]`). The technology stack in §L rests on the Home Assistant frontend's own dependency manifest and on the three.js sources (`[R11]`–`[R14]`). Three frontend behaviours the docs do not describe — the registry fields on `hass`, the more-info event, and the string keys of every context other than `states` — were read from the frontend source (`[R16]`); they are marked as source-established where used, because source is not a documented contract. A second pass on 2026-12-25 cross-checked the load-bearing external facts against a second source each (`[R17]`–`[R21]`), and three behaviours were settled by trial runs (`[R22]`). It corrected one error of the first draft, which had treated the Lit contexts as undocumented for custom cards — the custom-card page recommends them [R1]. The scene model, the placement model, the camera behaviour, the ergonomics rules, the configuration schema, and every number are **design decisions of this spec**; no implementation of this spec exists in this repository yet (established: `grep -rliE "floor ?plan|picture-elements|3d|isometric|three\.js" spec --include=en.md` returned no file before this spec was written, 2026-12-25), so no number here is backed by a measurement — each is marked provisional.

Boundaries: the single-card contract (`setConfig`, `set hass`, entity-change detection) is owned by `ha/lovelace-card-patterns`; the graphical editor contract by `ha/lovelace-card-editor`; entity-picker filtering by `ha/lovelace-card-entity-selector`; the size declaration by `ha/card-panel-sizing`; the `hass` data channels by `ha/frontend-data-api`; custom views and custom panels by `ha/lovelace-views-panels`; layout antipatterns by `ha/lovelace-layout-antipatterns`; the inner structure of the model file — hierarchy, naming, node metadata, model budget — by `ha/lovelace-3d-home-model`. This spec references them by slug and adds only what a 3D scene needs on top. Where it cannot follow a sibling rule, §A lists the deviation explicitly.

Readers: authors of the card and its editor, skill authors who scaffold or review such a card, and reviewers who judge an implementation against the acceptance criteria.

Quality scale marker: Lovelace cards are **not part of the HA quality scale** — the pattern lives outside the scale.

## Goals

- Render the dwelling as a real-time 3D dollhouse scene with a game-like camera: rotate, zoom, switch floors, cut walls away
- Let the user place any entity at **any** point in the scene — on the floor, on a wall, on furniture, or in mid-air — without a grid, a fixed slot list, or hand-edited coordinates
- Keep placements valid when the model is re-exported or the camera moves, by anchoring them in model space rather than screen space
- Show live entity state in the scene (icons, values, actual light, moving doors and covers, room tints) and make every placement actionable through the standard HA actions
- Make the view work as a dashboard and not as a demo: information in switchable layers, what needs attention visible at once, a room one tap away, no accidental switching
- Cost nothing while nothing happens: no frames when idle, no scene code loaded where the card is not shown, one model in memory however many cards show it
- Offer a positioning editor inside the HA card editor, with YAML remaining a complete and readable representation
- Stay usable without WebGL, without a pointer, and without sight of the canvas

## Non-Goals

- Authoring the 3D model — modelling tools, floor-plan capture, and texturing are upstream of this spec; it starts at an exported model file, whose required structure is defined in `ha/lovelace-3d-home-model`
- Pre-rendered image floor plans on the native picture-elements card — supported natively by HA; §A names when that is the right choice and stops there
- Indoor positioning of people or devices (BLE trilateration, UWB, mmWave target tracking) — the view may *display* a position a sensor reports, it does not compute one
- A room-, device-, or energy-management feature set — the view visualises and triggers; automation logic stays in HA
- Augmented or virtual reality presentation
- A second render path — §L names one stack; alternative scene libraries and a WebGPU renderer are not specified here
- Bundler configuration in detail — §L constrains the build's *output*, not its configuration file
- Changing the portfolio rules for ordinary cards — the sibling specs keep their rules; §A declares exceptions for this card only
- A custom panel or a custom view as the delivery shape — see `ha/lovelace-views-panels` if a sidebar page is wanted; the scene component may be reused there, but this spec specifies the card
- Distribution and release of the card (HACS, versioning) — not specified here

## Requirements

### A. Delivery shape, tier decision, and declared deviations

- **SHOULD** recommend the native picture-elements card in the card's documentation for the case where one fixed viewing angle is enough, placements need only two coordinates, and no wall or floor switching is wanted — that card positions elements by CSS `left`/`top` and supports moving them in the editor preview without custom code [R4]
- **MUST** deliver the 3D home view as a custom Lovelace card: a custom element referenced as `type: custom:<name>` [R1]
- **MUST** register the card in `window.customCards` with `type` and `name` so it appears in the card picker, and provide `getStubConfig` so a freshly added card renders something meaningful before a model is configured [R1]
- **MUST NOT** require a custom panel, a custom view, or a custom integration for the card to work — the frontend module registered as a dashboard resource is sufficient [R3]
- **MAY** ship alongside an integration that serves the module and the model; if it does, the card **MUST** still work when loaded as a plain resource
- **MUST** declare the minimum Home Assistant version it supports in its documentation, and **MUST** feature-detect any `hass` member that is newer than that version or not part of the documented contract before using it

**Declared deviations.** The card conforms to the sibling specs named under Boundaries except for the rules below. Each sibling spec carries a counter-reference to this list. Every rule of those specs that is not listed here applies unchanged.

| Sibling spec | Rule there | What this card does instead | Reason |
| --- | --- | --- | --- |
| `ha/lovelace-card-patterns` | Card is an `HTMLElement` subclass, no Lit; shadow root attached by hand | Card and editor are Lit elements; Lit attaches the shadow root (§L) | The card has dozens of reactive controls and an editor; the HA frontend itself is Lit [R11] |
| `ha/lovelace-card-patterns` | Card file under `custom_components/<domain>/www/`, auto-registered by the integration; the user never adds a resource by hand | The card is a plain dashboard resource [R3]; auto-registration applies only when an integration ships it | The card belongs to no integration |
| `ha/lovelace-card-patterns`, `ha/lovelace-card-editor` | Element names carry the integration-domain prefix | Element names carry the fixed prefix `home-3d-` (`home-3d-view`, `home-3d-view-editor`) | There is no integration domain |
| `ha/lovelace-card-entity-selector` | Every entity selector filters at least by the own integration | Entity selectors filter by the entity domains that suit the chosen placement kind (§E) | The card places entities of every integration |
| `ha/card-panel-sizing` R3 | A deterministic card returns `min_rows: rows` | `min_rows` is the smallest usable scene height, below the default `rows` (§H) | The scene scales with its box; there is no content that a smaller box would clip |

### B. Scene model (the dwelling)

- **MUST** load the dwelling from a glTF 2.0 asset in the binary `.glb` container, referenced by URL in the card configuration
- **MUST** accept several model files in one card — typically a dwelling and its garden (`ha/lovelace-3d-home-model` §J) — listed under `models` (§N), each loaded, cached, and size-checked on its own. A file of kind `dwelling` defines the scene's frame; a garden file is placed so that the `dwelling` pose it states coincides with the dwelling, unless the configuration gives a pose
- **MUST** let the configuration address a node as `<model key>/<node name>` and accept the bare node name where it is unique among the loaded files; an ambiguous bare name is reported in the editor and skipped in the view, like a missing node
- **MUST** interpret the model in glTF conventions: right-handed, `+Y` up, all linear distances in metres [R9] — and **MUST NOT** introduce a second unit or a card-specific up-axis
- **MUST** treat **named nodes** as the model's public interface: every node the configuration refers to is addressed by its glTF node name, never by index or by mesh order. The loader may change a name while loading — it replaces or drops characters and suffixes a repeated name — and keeps the original in `userData.name` (observed with three.js 0.188.0 [R22]); the card **MUST** match against the original name
- **MUST** accept every valid `.glb`, whatever its conformance level in `ha/lovelace-3d-home-model`: a model without that spec's metadata is rendered as plain geometry, and every role comes from the configuration (§N `nodes`)
- **MUST** take a node's role from its `extras.ha.role` or from the configuration, and **MUST NOT** infer a role from a name prefix alone
- **MUST** consume the model metadata as follows; the configuration overrides every value the model states:

| Metadata (`ha/lovelace-3d-home-model` §E) | Use in the card |
| --- | --- |
| `role: floor`, `level` | Entries and order of the floor switcher (§C) |
| `floor.height` | Height of "walls up"; reference for the clipping height of the other wall modes |
| `floor_id`, `area_id` | Name and icon from the HA registries; scope of bulk placement (§E) and room focus (§M) |
| `room.label` | Room name when no area is bound |
| `role: wall`, `exterior` | Wall modes and cutaway (§C); exterior walls **MAY** be treated differently from interior ones |
| `role: slab` | Surface for zone tints and for dragging placements (§E) |
| `role: ceiling`, `role: roof` | Hidden outside "walls up" (§C) |
| `motion` on door, window, cover | Default movement of an `object` placement (§D) |
| `entity_id` on plant, bed | Implicit `object` placement (§D); tint and attention follow the entity |
| `slab.surface`, `plant.form`, `plant.species`, `bed.bed_type` | Description of the element in the non-canvas list (§J) and in the editor |
| `entity_id` on door, window, cover | Implicit `object` placement (§D) |
| `role: anchor`, `suggest`, `entity_id` | Snap target in the editor; implicit placement when `entity_id` is present (§D) |
| `north_offset_deg` | Orientation of sun-dependent lighting (§F) |
| `kind`, `dwelling` (in a garden file) | Placing several files in one scene |

- **MUST** read floor and area names from the frontend's registry data: first from the `floors` and `areas` contexts — documented as available contexts [R2], their string keys source-established [R16] — and otherwise from `hass.floors` and `hass.areas`, which are source-established only (present in the frontend's `HomeAssistant` type [R16]; not named on the frontend data page [R2]). The card **MUST** work when neither answers, falling back to the model's `label` and to the node name
- **MUST** keep working when a referenced node is missing from the model: the affected binding is reported in the editor and skipped in the view, and the rest of the scene renders
- **MUST** show a loading state while the asset downloads and parses, and a readable error state when it fails — never an empty card
- **MUST** reject a model file larger than the configured limit — provisional default 25 MB — with the error state, before parsing it
- **MUST** hold one parsed model per URL for the whole page and share it between all card instances and the editor viewport; it is released when no instance has used it for a grace period — provisional default 30 seconds — so a view switch and return does not download or parse again
- **MUST NOT** fetch or parse the model on a state update, a resize, or a camera move

### C. Camera and dollhouse presentation

- **MUST** provide an orbiting camera around the dwelling with rotation, zoom, and pan, each clamped so the camera can neither pass below the floor nor leave the model out of sight
- **MUST** offer rotation in quarter-turn steps as an explicit control in addition to free orbiting, so the four classic dollhouse views are one action away
- **MUST** offer a floor switcher when more than one floor is bound: selecting a floor shows it and everything below, and hides every storey above
- **MUST** order the floors of all loaded files in one sequence by `level` and show floors of equal level together, so a garden's ground appears with the dwelling's ground floor
- **MUST** offer five wall modes: **walls up** (full height), **cutaway** (walls between camera and interior lowered, the others kept), **walls half** (every wall lowered to half height), **walls transparent** (every wall solid at its base and see-through above it), and **walls down** (all walls lowered to a low outline)
- **MUST** lower a wall by **clipping** it at a height, together with everything that hangs on it, and **MUST NOT** lower it by scaling — scaling would distort the doors, windows, and placements attached to the wall
- **MUST** recompute the cutaway when the camera rotates, so the interior stays visible from every side
- **MUST** lower every wall of the selected floor in walls half to half of that floor's `height`, interior and exterior walls alike and independent of the camera — the mode exists to give a clear view into every room at once while the walls still read as walls and doors and windows stay recognisable; a placement anchored above the cut **MUST** stay visible at its position
- **MUST** draw every wall of the selected floor in walls transparent in two parts split at a base height of 0.50 m above the floor: opaque below, so the floor plan reads as solid walls, and translucent above up to full height, so the rooms behind stay visible while doors, windows, and wall heights remain recognisable; what hangs on the wall is split at the same height, and the translucent part **MUST NOT** hide a placement or block a tap on one behind it
- **MUST** hide ceilings and roofs of the selected floor in every wall mode other than walls up
- **SHOULD** default to cutaway and to an oblique view from above, which is the presentation the "dollhouse" goal describes
- **MUST** let the configuration name camera presets — orientation, distance, target, floor, and wall mode (§N `views`) — and select one as the initial view; without a preset the card computes an overview that frames the whole model
- **SHOULD** offer a "reset view" control that returns to the initial view
- **MAY** return to the initial view after a configurable idle period, which suits unattended wall displays
- **MUST** animate camera and wall transitions only when the user has not asked for reduced motion (`prefers-reduced-motion`); with reduced motion the change is immediate

### D. Placement model (free positioning)

A **placement** binds one entity to one anchor in the scene and to one visual representation. The normative keys are in §N.

- **MUST** express the anchor of a `marker`, `label`, or `light` placement as a position of three real numbers in metres — any point in the scene's volume is a legal anchor; the model does not restrict placements to a grid, to surfaces, to rooms, or to a predefined slot list
- **MUST** store the position **relative to a named node** (`relative_to`) and never in screen pixels, view percentages, or camera-dependent coordinates. When `relative_to` is absent, the reference is the placement's `floor` node; when that is absent too, it is the model's only floor — a configuration for a model with several floors **MUST** state one of the two
- **MUST** support `relative_to` pointing at any named node, so a placement can ride with a movable object (a sensor on a door leaf follows the door when it opens)
- **MUST** derive the storey of a placement from its `floor` or from the floor above its `relative_to` or target node, so the floor switcher in §C hides it with its storey
- **MUST** promise position stability exactly as far as the model does: a placement keeps its physical location when the camera moves, and when the model is re-exported with the same node names **and** unchanged node frames (`ha/lovelace-3d-home-model` §B)
- **MAY** store an orientation and a scale per placement for representations where they are visible (a directional spotlight, a camera's field of view, a wall-mounted panel)
- **MUST** reference the entity by `entity_id`; device, area, and label are resolved from the entity, not stored redundantly
- **MUST** allow several placements for the same entity (a ceiling light group with four fixtures) and several entities at the same anchor
- **MUST** support these representation kinds, selected per placement:
  - **marker** — an icon that always faces the camera, coloured by state
  - **label** — a state or attribute value as text, optionally with a name
  - **light** — an actual light source in the scene whose intensity and colour follow a light entity
  - **object** — a binding of a named model node to entity state: visibility, colour or emission, or movement
  - **zone** — a tint over a room's slab driven by a state (presence, temperature, air quality)
- **MUST** address the target of an `object` or `zone` placement by `node`; these two kinds have no `position`
- **MUST** move an `object` by an **open fraction** between `0` (the node's rest pose) and `1` (the full `range` of its `motion`), where `motion` comes from the model and a `motion` in the placement replaces the model's entirely
- **MUST** derive the open fraction from the entity as follows unless the placement says otherwise (§N `drive`): a numeric position attribute, where the entity has one, scaled to `0`–`1`; otherwise `1` for the states `on` and `open`, `0` for `off` and `closed`. For a node whose model metadata says its rest pose is the open one, the fraction is inverted
- **MUST** create an **implicit placement** for every model node that carries an `entity_id` and has no placement in the configuration referring to it: an anchor yields the kind its `suggest` implies (`light` → `light`, `sensor` → `label`, anything else → `marker`), a door, window, cover, plant, or bed yields `object`
- **MUST** let the configuration replace an implicit placement (a placement with `anchor:` or `node:` naming the same node) or suppress it (`hidden: true` on such a placement)
- **MUST** keep marker and label sizes constant on screen across zoom levels within a configured minimum and maximum, so they stay legible when the camera is far away and do not swallow the scene when it is close
- **MUST** keep a marker visible when scene geometry would hide it, unless the placement sets `occlusion: true`; a hidden sensor is the failure mode this view exists to prevent
- **SHOULD** resolve overlapping markers by clustering or offsetting them rather than drawing them on top of each other
- **MUST** version the configuration schema with an explicit integer field and **MUST** reject an unsupported version in `setConfig` with an error message that names the supported version — HA renders the thrown error as an error card [R1]

### E. Positioning editor

- **MUST** provide a graphical editor through `getConfigElement`, conforming to `ha/lovelace-card-editor`, and report every change by dispatching `config-changed` with the complete new configuration [R1]
- **MUST** embed an interactive viewport of the scene **inside the editor element**. A custom card's preview has no documented way to report pointer interaction back to its editor: the custom-card page [R1] documents `getConfigElement`, `getStubConfig`, and `config-changed` and no preview-to-editor channel, and the native picture-elements editor implements its preview-drag [R4] with an internal bridge object of the frontend (`PictureElementsEditorBridge` in the editor's source [R18]), not with a public event. That mechanism is therefore **not** available to a custom card
- **MUST** let the user create a placement by picking an entity and then pointing at the scene: the pointed-at surface point becomes the anchor
- **MUST** let the user move an existing placement by dragging it; dragging follows the surface under the pointer (slab, wall, furniture) by default and keeps the placement's `relative_to`, converting the new point into that node's frame
- **MUST** let the user move a placement off every surface — a height handle or an axis gizmo — so mid-air anchors (a pendant lamp, a ceiling sensor seen with the ceiling hidden) are reachable
- **MUST** show the anchor's three coordinates as editable numeric fields, in metres, so an exact value can be typed
- **MUST** support keyboard adjustment of the selected placement along each axis, with a fine and a coarse step
- **MAY** offer snapping (to a step, to surfaces, to model anchors, to other placements) as an option; snapping **MUST** be possible to switch off, because free positioning is the requirement
- **MUST** offer **bulk placement**: for every room bound to an HA area, the editor lists that area's entities that have no placement yet and places the selected ones in one step — at a model anchor whose `suggest` matches the entity's domain where one is free, otherwise spread over the room's slab. The entity-to-area relation comes from the `entities` and `devices` registry data, obtained as in §B (contexts first, `hass` fields second); without it the list is empty and the feature is hidden
- **MUST** filter the entity picker by the domains that suit the chosen kind (`light` for kind `light`; any domain for `marker` and `label`) and offer the model's named nodes as a pick list wherever the configuration takes a node name; **SHOULD** allow picking a node by pointing at it in the viewport
- **MUST** list every placement, including implicit ones and those whose entity or node no longer exists, and let the user repair, override, or delete them
- **SHOULD** offer undo and redo for placement edits within an editor session
- **MUST** emit a configuration that is complete and readable as YAML: no opaque blobs, no editor-only state, coordinates rounded to millimetres
- **MUST** accept a configuration written entirely by hand; the editor is a convenience, not the only path

### F. Live state

- **MUST** take entity state from the `states` context, requested through the `context-request` event with the key `states` and `subscribe` set — the way the custom-card page recommends [R1] — release the subscription when the card disconnects, and **MUST** apply entity-change detection per `ha/lovelace-card-patterns`: only placements whose state object changed are updated. The `hass` property stays the channel for service calls and formatters [R2] and the fallback for state when no context provider answers
- **MUST NOT** rebuild the scene, reload the model, or reset the camera on a state update
- **MUST** render on demand: a frame is drawn when state, camera, size, or an animation changed, and no render loop runs while nothing changes — a dashboard is static most of the time and the device may run for days
- **MUST** coalesce state changes: however many entities change within one display frame, the scene is updated and drawn at most once for it
- **MUST NOT** update or draw for a placement that is not visible — on a hidden floor or in a hidden layer (§M)
- **MUST** format state values and entity names through the frontend formatters (`hass.formatEntityState`, `hass.formatEntityAttributeValue`, `hass.formatEntityName`) rather than assembling value and unit by hand [R2]; `formatEntityName` is recent (`ha/frontend-data-api` records it as available since HA 2026.4, as does the developer blog [R20]), so the card **MUST** fall back to the entity's `friendly_name` attribute when it is absent
- **MUST** render `unavailable` and `unknown` visibly distinct from every regular state, for every representation kind
- **MUST** render a placement whose entity does not exist as a visible warning marker in the view and as an error entry in the editor — never as a silent gap and never as a thrown exception
- **MUST** drive a **light** placement from the light entity: off means no contribution, on means a contribution scaled by brightness and tinted by the entity's colour when it reports one
- **MUST** keep the **number** of light sources in the scene constant while the view is shown: a light that is off has intensity zero, it is not removed. three.js compiles its material programs for a given number of lights [R12], [R19], so adding or removing a light on every switch would recompile shaders and stall the frame
- **MUST** serve light placements from a fixed pool of real light sources — provisional default 8 — assigned to the placements that contribute most to the visible floor, and render every further light placement as an emissive glow without illumination
- **MUST** apply a tint or an emission change to a material instance that belongs to that node alone, cloning a shared material first, so tinting one room never recolours another
- **MUST** animate an `object` only as a **transition** between two open fractions, and only under the reduced-motion rule of §C
- **MAY** offer continuous animation (a spinning fan) as an opt-in per placement; it **MUST** be off by default, **MUST** stop while the card is not visible, and **MUST** be capped — provisional default 15 frames per second — because it is the one feature that defeats rendering on demand
- **MAY** derive ambient lighting from the sun entity, so the scene darkens at night and the effect of lamps becomes visible
- **MUST** map a state to a colour through a mapping declared in the configuration (§N `state_colors`, `states`); the defaults **MUST** take their colours from the active HA theme so the view follows light and dark mode

### G. Interaction

- **MUST** support `tap_action`, `hold_action`, and `double_tap_action` per placement with the standard action configuration — `more-info`, `toggle`, `perform-action`, `navigate`, `url`, `assist`, `none`, including `confirmation` [R5]
- **MUST** default `hold_action` to `more-info`, and `tap_action` to `toggle` for entities that can be toggled and to `more-info` otherwise [R5] — with the exception below
- **MUST** default `tap_action` to `more-info`, never to `toggle`, for the domains `lock` and `alarm_control_panel` and for covers of the device classes `garage`, `gate`, and `door`: a spatial view invites tapping, and a stray tap must not open a house. The user can still configure `toggle`, and **SHOULD** then be offered `confirmation`
- **MUST** execute service-calling actions through `hass.callService` [R2]
- **MUST** open the more-info dialog by dispatching the `hass-more-info` event with the entity id from the card element, bubbling and composed — the mechanism the frontend's own action handler uses and the frontend's root element listens for (source-established [R16], [R18]; not named in the developer docs [R1], [R2]). Because it is not a documented contract, an implementation **MUST** re-verify it against the frontend source when it raises its minimum HA version
- **MUST** distinguish a tap on a placement from a camera gesture: a pointer that moves more than a threshold before release — provisional default 8 CSS pixels — is a camera drag and triggers no action
- **MUST** give every actionable placement a pointer target of at least 24 by 24 CSS pixels and **SHOULD** give it at least 44 by 44 CSS pixels, independent of the marker's drawn size and of the zoom level [R10]
- **MUST** show which placement the pointer or the keyboard focus is on before the action fires
- **MUST NOT** trigger an action from the editor viewport — in the editor, pointing selects and drags

### H. Dashboard integration

- **MUST** be usable as the single card of a **panel view**, which renders exactly one card at full width and has no badges [R6]
- **MUST** declare its size as a **deterministic** card in the sense of `ha/card-panel-sizing`: the height follows from the configuration, not from content
- **MUST** return from `getGridOptions` a numeric `rows` taken from the configuration (§N `rows`, provisional default 8), `columns: 12`, `min_columns: 6`, and `min_rows: 4` [R1]; in the sections view the scene fills the grid cell it is given
- **MUST** return from `getCardSize` the card's height divided by 50 pixels, rounded up [R1]; in masonry views and stacks the height follows from the configured `aspect_ratio` and the card's width
- **MUST** offer `height: fill` for panel views, where the card takes the height of the viewport that remains below the dashboard header instead of an aspect ratio
- **MUST NOT** hard-code a pixel height
- **MUST** follow its container: the canvas resizes with the card (observed, not polled), keeps the camera target, and never shows a stretched frame
- **MUST** stop rendering while the card is not visible (another view is shown, the tab is hidden) and **MUST** release its rendering context and GPU buffers in `disconnectedCallback`, re-creating them in `connectedCallback` from the shared parsed model of §B
- **MUST** handle a failure to obtain a WebGL context — browsers limit how many a page may hold (Chromium: 16 per renderer process, 8 on Android; WebKit: 16; beyond the limit the oldest context is lost [R21] — an Android wall tablet reaches it with eight scenes) — with the fallback of §J, and **MUST** recover from a lost context by restoring the scene without a page reload
- **MUST** leave page scrolling intact where the card is one of several: outside a panel view, a wheel or a one-finger vertical drag over the card scrolls the dashboard until the user has activated the scene by tapping it; activation ends when the user taps outside or presses Escape. In a panel view the scene takes these gestures at once. The behaviour is configurable (§N `gestures`)
- **MUST** take background, text, and accent colours from the active HA theme and follow a theme change without reloading the model
- **MUST** keep the on-screen controls operable at phone width, and **MAY** collapse them into a single menu there
- **MAY** offer a display mode without on-screen controls for wall-mounted displays
- **MUST** persist view state that the user changes at runtime (floor, wall mode, camera, layer visibility) only locally for the session; the configuration changes only through the editor

### I. Performance and device budget

Every number in this section is **provisional**: a starting budget chosen for a mid-range wall tablet, not a result. No implementation exists to measure (see Context); an implementation **MUST** replace them with measured values for its reference devices and record the measurement.

- **MUST** declare a reference device class in the card's documentation and adopt the model budget of `ha/lovelace-3d-home-model` §H for it; that spec owns the model numbers
- **MUST** warn in the editor when the loaded model exceeds the budget, with the measured figures
- **MUST** cap the rendering resolution independently of the device pixel ratio — provisional default: a pixel ratio of at most 2
- **SHOULD** reach 30 frames per second during camera movement on the reference device and **MUST** return to zero rendered frames when idle (§F)
- **MUST** keep the number of simultaneously shown markers and labels within a budget — provisional default 60 — by clustering and by layers (§M); positioning DOM elements every frame during a camera move is the second cost centre after lights
- **SHOULD** offer a quality setting (shadows, size of the light pool, antialiasing, resolution cap) with an automatic mode that lowers quality when frame time exceeds the target
- **MUST** parse the model without blocking the main thread for longer than 200 milliseconds at a stretch — provisional — so the loading state of §B stays responsive
- **MUST** stay within a module-size budget — provisional: 50 kB for the entry module and 350 kB for the scene module, both compressed — and record the measured sizes (§L)

### J. Accessibility and fallback

- **MUST** provide a non-canvas representation of every placement: a list, grouped by floor and area, with the entity name, its formatted state, and its actions — the canvas content is not exposed to assistive technology
- **MUST** make that list reachable from the on-screen controls while the scene is shown, and present in the accessibility tree at all times
- **MUST** make every action reachable by keyboard, through that list or through focus traversal of the placements, with a visible focus indication
- **MUST** show the list instead of the scene when WebGL is unavailable or the model fails to load, so the dashboard still reports state and still triggers actions
- **MUST NOT** rely on colour alone to convey state; a marker's state is also carried by icon shape, a badge, or text
- **MUST** honour `prefers-reduced-motion` for every animation (§C, §F)
- **SHOULD** let the camera be operated by keyboard (rotate, zoom, floor, wall mode)

### K. Security and privacy

- **MUST** document that a model served from the `www` directory is reachable at `/local/` **without authentication** by anyone who knows the URL [R3], [R8], and that a model of a dwelling reveals its layout — and, at the `bound` level of `ha/lovelace-3d-home-model`, the entity identifiers of its sensors, cameras, and locks
- **SHOULD** recommend an authenticated serving path for the model where the deployment offers one; which mechanism that is for a frontend-only card is an open question
- **MUST NOT** load code or assets from a third-party origin at runtime — a home dashboard has to work without internet access and must not report its use to a CDN; everything the card needs is shipped with it (§L)
- **MUST** render entity names, states, and attribute values as text, never as markup
- **MUST** treat the model file as untrusted input: a malformed or oversized asset results in the error state of §B, not in an unresponsive dashboard
- **MUST NOT** embed credentials or tokens in the configuration; URLs in the configuration are fetched with the session the frontend already has

### L. Technology stack

The stack is chosen for one property above all: the card must behave like a part of the Home Assistant dashboard, not like an embedded foreign application. It therefore reuses what the HA frontend itself is built on wherever that is possible, and confines the 3D-specific technology to the canvas.

| Layer | Choice | Why it fits the HA dashboard |
| --- | --- | --- |
| Language | TypeScript, strict mode | The HA frontend is written in TypeScript [R11] |
| Component layer | Lit 3 | The HA frontend's own component library [R11]; the official card and editor examples use `LitElement` [R1] |
| Editor forms | The frontend's `ha-form` element and selectors, guarded | The editor looks and behaves like every native card editor |
| Scene renderer | three.js `WebGLRenderer` | MIT-licensed, ES-module build, glTF loader and orbit camera as first-party addons [R12] |
| Model loading | `GLTFLoader` (three.js addon) | Reads the glTF 2.0 asset of §B, including `EXT_meshopt_compression` [R13] |
| Camera | `OrbitControls` (three.js addon) | Provides the polar-angle and distance clamps §C requires [R13] |
| Wall lowering | three.js material clipping planes | Cuts a wall and what hangs on it at a height without changing its geometry [R12] |
| Markers and labels | DOM elements positioned over the canvas (`CSS2DRenderer`, three.js addon) | Real DOM: inherits HA theme variables, HA icons, focus, and pointer targets [R13] |
| Model compression | Meshopt | Its decoder is one self-contained module; no separate decoder files [R13] |
| Theming | HA theme CSS variables | The same variables every card consumes; follows light and dark mode [R14] |
| Build | Vite in library mode: a small entry module plus a lazily loaded scene module | Resources are registered once for the whole frontend, not per dashboard [R15] |
| Tests | Vitest for the logic that needs no GPU | — |

**Harmony with the HA frontend**

- **MUST** be written in TypeScript with `strict` enabled
- **MUST** build the card element, the editor element, and all on-screen controls with Lit — the library the HA frontend itself uses (established: `lit` 3.3.3 in the frontend's `package.json`, 2026-12-25 [R11])
- **MUST** bundle its own copy of Lit and **MUST NOT** import a JavaScript module, or use a library instance or a global, that the HA frontend happens to load — the documented contract between frontend and card is the custom element and its properties [R1], not shared modules. Contexts need no shared module: they are requested by key through the `context-request` event [R1], so the card's own copy of `@lit/context` interoperates with the frontend's providers
- **MAY** use custom elements the frontend has registered — `ha-form`, its selectors, the card container, the icon element — by tag name. None of them is a documented API for use inside a custom editor or card (the custom-card page documents the form schema only through `getConfigForm` [R1]; `grep -i "ha-card\|ha-icon" custom-card.md` on the 2026-12-25 revision returned nothing), so each use **MUST** be guarded: the card checks that the element is defined, waits a bounded time for it, and otherwise renders its own fallback
- **SHOULD** render every non-spatial editor field (model URL, entity, bindings, actions, quality) through `ha-form` with the frontend's selectors, with plain Lit inputs as the guarded fallback; only the 3D viewport and the placement list are custom editor UI by design
- **MUST** draw markers, labels, on-screen controls, and the non-canvas list of §J as DOM elements, and **MUST NOT** draw text or icons into the WebGL scene as sprites or textures — DOM elements take their typography and colours from the HA theme, carry focus and accessible names, and satisfy the pointer-target sizes of §G without extra hit-testing
- **MUST** take every colour that is not part of the model from HA theme CSS variables — set per theme and per light/dark mode [R14] — both in the DOM layer and, read through computed style, for scene colours such as background, zone tints, and state colours
- **MUST** use the Material Design Icons set the frontend uses [R11] for its own icons, and the entity's own icon for a marker
- **MUST NOT** restyle or reach into HA frontend elements outside its own shadow root

**Scene rendering**

- **MUST** render the scene with three.js through its `WebGLRenderer`, which requests a WebGL 2 context [R12]
- **MUST NOT** use the three.js WebGPU renderer in this revision of the spec — it is a separate build entry (`three/webgpu`) [R12], and whether the webviews of wall-tablet apps support WebGPU was not investigated
- **MUST** import three.js and its addons as ES modules (`three`, `three/addons/…`) so the bundler includes only what the card uses [R12]
- **MUST** pin three.js to an exact version: it publishes `0.x` releases (0.188.0 on 2026-12-25 [R12]), so a version range gives no compatibility promise; updates go through the dependency bot and the acceptance criteria
- **MUST** load the model with `GLTFLoader` and control the camera with `OrbitControls`, configuring its angle and distance limits to implement the clamps of §C, rather than re-implementing either
- **MUST** implement wall lowering with clipping planes on the wall's materials (§C) [R12], and the split of walls transparent as two draws of the same geometry — an opaque one clipped above the base height and a translucent one clipped below it, without depth writes; this doubles the draw calls of the walls while the mode is active and counts against the budget of §I
- **MUST** position markers and labels with `CSS2DRenderer` or an equivalent projection of the anchor to screen coordinates — the DOM element is the marker; the scene holds only its anchor
- **MUST** implement the on-demand rendering of §F by calling the renderer when something changed, and **MUST NOT** install a permanent animation loop
- **MUST** implement the lost-context recovery of §H on the canvas's `webglcontextlost` and `webglcontextrestored` events

**Model compression**

- **MUST** support Meshopt-compressed models (`EXT_meshopt_compression`) and bundle the Meshopt decoder, which three.js ships as a single module with the decoder embedded [R13]; in a trial run it became ready without a single network request [R22] — `ha/lovelace-3d-home-model` allows a model to require that extension
- **MUST NOT** support Draco geometry compression or KTX2/Basis texture compression in this revision — both loaders fetch separate WebAssembly decoder files [R13], and `ha/lovelace-3d-home-model` forbids both in a conforming model

**Build and delivery**

- **MUST** build to a small **entry module** — the one URL registered as a dashboard resource of `type: module` [R3] — that defines the card element, registers it in `window.customCards`, validates configuration, and holds no three.js code
- **MUST** load the **scene module** (three.js, addons, decoder, scene logic) by a dynamic import relative to the entry module's own URL, the first time a card instance is connected. Dashboard resources are configured once for the frontend, not per dashboard [R15]; a single bundle would make every dashboard pay for the scene library, including those that never show the card
- **MUST** ship the entry module, the scene module, and the editor module as files in one directory on one origin; no third-party origin (§K), no separately hosted worker or WebAssembly file
- **SHOULD** use Vite in library mode as the bundler; another bundler is acceptable when its output meets the previous requirements. Established by a trial build: library mode with the `es` format emitted the entry module and the dynamically imported scene module as two files, the entry holding no three.js code [R22]
- **MUST** declare three.js and Lit as the only runtime dependencies beyond the card's own code, and **MUST** justify any further runtime dependency in the card's documentation — every dependency is shipped to a wall tablet
- **MUST** keep geometry mathematics, coordinate transforms, and configuration validation free of DOM and WebGL imports, and cover them with unit tests that run without a GPU
- **MUST** record the compressed size of each built module in the card's documentation and re-measure it on every three.js update — the card itself does not exist, so the budget in §I is a target. The only observation is a lower bound from the trial build of an empty shell [R22]: 6.4 kB for the entry module (Lit, element registration) and 180 kB for the scene module (renderer, glTF loader, orbit controls, label renderer, Meshopt decoder), both gzip-compressed, without any card logic

### M. Dashboard ergonomics

A scene with eighty markers is a picture, not a dashboard. These rules decide what is shown when.

- **MUST** assign every placement to a **layer**. Without an explicit `layer`, the layer follows from the entity domain: `lighting` (light, switch), `climate` (climate, fan, humidifier, and sensors of the device classes temperature and humidity), `security` (lock, alarm_control_panel, camera, and binary sensors of the device classes door, window, opening, motion, smoke), `covers` (cover), `plants` (plant, valve, lawn_mower, sensors of the device class moisture, and every placement on a `plant` or `bed` node), and `other`
- **MUST** offer a layer switcher on screen and let the configuration declare the layers, their names, their icons, and which are visible initially (§N `layers`)
- **MUST** allow a camera preset to state its visible layers, so "evening lighting" and "security check" are each one tap
- **MUST** show a placement in an **attention** state whatever layer is visible: by default `unavailable`, and any state the placement lists under `attention` (§N). A window left open is visible in the lighting layer too
- **SHOULD** show an attention summary on screen — a count that, when tapped, lists the affected placements and moves the camera to each
- **MUST** offer **room focus**: tapping a room's slab where no placement is hit moves the camera to frame that room and lowers the walls around it; a second tap elsewhere or "reset view" returns. A `zone` placement **MAY** bind this tap to an action instead (navigate to that room's view)
- **MUST** keep `label` placements readable: a label shows the value, at most one line of name, and no more than the budget of §I at once; beyond it labels collapse to markers until the camera is closer
- **SHOULD** document the two intended compositions: as the only card of a panel view for a wall display, and as a full-width card at the top of a sections view with ordinary cards for detail below it
- **MUST NOT** embed other cards inside the scene or re-implement entity controls there — detail belongs to the more-info dialog and to neighbouring cards

### N. Configuration schema

The keys below are normative. A key not listed here is rejected in `setConfig`. "Model" in the Default column means the value comes from the model's metadata (§B).

**Top level**

| Key | Type | Required | Default | Meaning |
| --- | --- | --- | --- | --- |
| `type` | string | yes | — | `custom:home-3d-view` |
| `schema_version` | integer | yes | — | `1` for this spec |
| `model` | string (URL) | one of `model`, `models` | — | The `.glb` to load, when there is one file |
| `models` | map: key → model entry | one of `model`, `models` | — | Several files in one scene (§B) |
| `nodes` | map: node name → node entry | no | model | Supplies or overrides roles and bindings |
| `placements` | list of placement | no | implicit placements only | See below |
| `views` | map: name → view preset | no | computed overview | Camera presets |
| `initial_view` | string | no | first of `views` | Preset shown on load |
| `layers` | map: name → layer entry | no | built-in layers of §M | Layer declarations |
| `state_colors` | map: domain → (state → colour) | no | theme defaults | A colour is a CSS colour or a theme variable name |
| `aspect_ratio` | string `w:h` | no | `16:9` | Height in masonry views and stacks |
| `height` | `ratio` \| `fill` | no | `ratio` | `fill` for panel views (§H) |
| `rows` | integer | no | `8` | Height in the sections view (§H) |
| `gestures` | `auto` \| `always` \| `on_activate` | no | `auto` | Scroll behaviour (§H); `auto` is `always` in a panel view |
| `controls` | boolean | no | `true` | On-screen controls |
| `idle_reset` | integer (seconds) | no | off | Return to the initial view when idle |
| `quality` | `auto` \| `low` \| `medium` \| `high` | no | `auto` | §I |
| `max_model_size` | number (MB) | no | `25` | §B |

**Model entry** (`models.<key>`)

| Key | Type | Default | Meaning |
| --- | --- | --- | --- |
| `url` | string (URL) | — | The `.glb` to load; required |
| `position` | `[x, y, z]` (metres) | from the model (§B) | Where the file's root node stands in the scene |
| `rotation_deg` | number | from the model (§B) | Rotation about `+Y` |
| `visible` | boolean | `true` | Whether the file is shown initially |

**Node entry** (`nodes.<name>`)

| Key | Type | Meaning |
| --- | --- | --- |
| `role` | `floor` \| `room` \| `wall` \| `slab` \| `ceiling` \| `roof` \| `door` \| `window` \| `cover` \| `furn` \| `anchor` \| `plant` \| `bed` \| `stair` | Role of the node |
| `floor_id`, `area_id` | string | HA binding |
| `level`, `height` | number | Floor order and wall height |
| `exterior` | boolean | Exterior wall |
| `motion` | object `{ type, axis, range, rest }` | As in `ha/lovelace-3d-home-model` §E |
| `name` | string | Display name |

**View preset** (`views.<name>`)

| Key | Type | Default | Meaning |
| --- | --- | --- | --- |
| `floor` | node name | top floor | Selected floor |
| `walls` | `up` \| `cutaway` \| `half` \| `transparent` \| `down` | `cutaway` | Wall mode |
| `azimuth`, `elevation` | number (degrees) | `45`, `50` | Direction the camera looks from |
| `distance` | number (metres) | fits the model | Distance from the target |
| `target` | `[x, y, z]` (metres, `home` frame) | model centre | Point the camera orbits |
| `layers` | list of layer names | unchanged | Layers visible in this preset |

**Layer entry** (`layers.<name>`): `name` (string), `icon` (string), `visible` (boolean, default `true`), `domains` (list of entity domains assigned to it by default).

**Placement**

| Key | Type | Applies to | Required | Default | Meaning |
| --- | --- | --- | --- | --- | --- |
| `entity` | entity id | all | yes | — | The bound entity |
| `kind` | `marker` \| `label` \| `light` \| `object` \| `zone` | all | yes | — | Representation |
| `position` | `[x, y, z]` (metres) | marker, label, light | yes, unless `anchor` | — | Anchor in the frame of `relative_to` |
| `anchor` | node name | marker, label, light | no | — | Use a model anchor instead of `position` |
| `relative_to` | node name | marker, label, light | no | the `floor` node | Reference frame |
| `floor` | node name | marker, label, light | when several floors and no `relative_to` | the only floor | Storey |
| `node` | node name | object, zone | yes | — | Target node (a room for `zone`) |
| `rotation` | `[x, y, z]` (degrees) | marker, label, light | no | `[0, 0, 0]` | Orientation |
| `scale` | number | marker, label, light | no | `1` | Size factor |
| `layer` | layer name | all | no | by domain (§M) | Layer |
| `name` | string | marker, label | no | formatted entity name | Display name |
| `icon` | string | marker | no | entity icon | Icon |
| `attribute` | string | label | no | — | Show this attribute instead of the state |
| `states` | map: state → `{ color, visible, emissive }` | all | no | `state_colors` | Appearance per state |
| `attention` | list of states | all | no | `[unavailable]` | States that show through every layer |
| `motion` | object `{ type, axis, range, rest }` | object | no | model | Replaces the model's motion |
| `drive` | object `{ attribute, min, max, invert }` | object | no | rule of §D | How the open fraction is derived |
| `animate` | boolean | object | no | `false` | Continuous animation (§F) |
| `occlusion` | boolean | marker, label | no | `false` | Let geometry hide it |
| `size` | object `{ min, max }` (CSS pixels) | marker, label | no | `{ 24, 48 }` | On-screen size range |
| `tap_action`, `hold_action`, `double_tap_action` | action | all | no | §G | Standard HA actions |
| `hidden` | boolean | all | no | `false` | Suppress an implicit placement |

An example that uses the schema:

```yaml
type: custom:home-3d-view
schema_version: 1
model: /local/home/apartment.glb
height: fill
initial_view: overview
views:
  overview: { floor: floor_ground, walls: cutaway, azimuth: 45, elevation: 50 }
  security: { floor: floor_ground, walls: down, layers: [security] }
placements:
  - entity: sensor.living_room_temperature
    kind: label
    floor: floor_ground
    position: [3.20, 1.10, 2.45]        # metres, in the floor's frame
  - entity: light.kitchen_ceiling
    kind: light
    anchor: anchor_kitchen_ceiling      # a point the model provides
  - entity: cover.living_room_blind
    kind: object
    node: cover_living_room
    drive: { attribute: current_position, min: 0, max: 100 }
  - entity: binary_sensor.balcony_door_contact
    kind: marker
    relative_to: door_balcony           # rides with the door leaf
    position: [0.40, 1.90, 0.02]
    attention: ["on", unavailable]
    tap_action: { action: more-info }
```

## Acceptance Criteria

These criteria roll several requirements together; every requirement above stays normative on its own.

- [ ] The artifact is a custom Lovelace card that appears in the card picker, renders from its stub configuration, and needs no custom panel, view, or integration (§A)
- [ ] The documentation states the minimum HA version and when the native picture-elements card is the better choice (§A)
- [ ] Every deviation from a sibling spec is in the §A table, and each sibling spec carries the counter-reference (§A)
- [ ] Any valid `.glb` loads; a model without metadata renders as plain geometry with roles taken from the configuration (§B)
- [ ] A model that describes itself per `ha/lovelace-3d-home-model` is usable without per-node configuration, each metadata key is consumed as the §B table says, and the configuration overrides the model (§B)
- [ ] The card works when the registry data for floors, areas, entities, or devices is available neither from the contexts nor from `hass` (§B, §E)
- [ ] Loading, failure, and an oversized file each have a visible state; a missing node degrades one binding, not the scene (§B)
- [ ] Two card instances and the editor share one parsed model, and a view switch and return within the grace period neither downloads nor parses again (§B)
- [ ] A dwelling and a garden file load into one scene, placed by the garden's stated pose or by the configuration, with floors of equal level shown together and nodes addressable as `<model key>/<node name>` (§B, §C, §N)
- [ ] A plant or bed node with `entity_id` yields an implicit placement in the `plants` layer (§D, §M)
- [ ] The camera orbits, zooms, and pans within clamps, and rotates in quarter-turn steps (§C)
- [ ] Floor switching hides the storeys above the selected floor together with their placements (§C, §D)
- [ ] The five wall modes exist, the cutaway follows the camera, walls half lowers every wall of the selected floor to half the floor's height with placements above the cut still visible, walls transparent shows every wall opaque up to 0.50 m and translucent above without hiding or blocking placements, and walls are lowered by clipping with their doors and windows undistorted (§C)
- [ ] Camera presets, the computed overview, and "reset view" work as configured (§C)
- [ ] A placement can be anchored at an arbitrary point in space — on a surface or in mid-air — with no grid or slot restriction (§D)
- [ ] A placement keeps its physical location after the camera moves and after a re-export with unchanged node names and node frames (§D)
- [ ] A placement anchored to a movable node moves with it (§D)
- [ ] All five representation kinds — marker, label, light, object, zone — are available (§D)
- [ ] An object moves by the open fraction derived from state or position attribute, and a placement's `motion` replaces the model's (§D)
- [ ] A model node with `entity_id` yields an implicit placement that the configuration can replace or hide (§D)
- [ ] Markers stay legible and visible across zoom levels and behind geometry (§D)
- [ ] An unsupported schema version and an unknown key are rejected in `setConfig` with a message (§D, §N)
- [ ] The editor contains its own interactive viewport, and a placement can be created, dragged along surfaces, lifted off them, typed numerically, and nudged by keyboard (§E)
- [ ] Bulk placement lists an area's unplaced entities and places the selected ones at matching anchors or on the slab (§E)
- [ ] The editor lists implicit and broken placements and lets the user repair, override, or delete them (§E)
- [ ] Snapping, if present, can be switched off (§E)
- [ ] The editor's output is complete, readable YAML, and a hand-written configuration loads (§E)
- [ ] Entity state comes from the `states` context, with `hass` as the fallback; state updates touch only the affected visible placements, are coalesced to one draw per display frame, and no frame is rendered while nothing changes (§F)
- [ ] Values and names come from the frontend formatters, with the `friendly_name` fallback (§F)
- [ ] `unavailable`, `unknown`, and a missing entity each have a distinct visible rendering (§F)
- [ ] Switching a light changes an intensity and never the number of light sources; lights beyond the pool glow without illuminating (§F)
- [ ] Tinting one room or object never recolours another that shares its material (§F)
- [ ] Continuous animation is off by default, capped, and stops when the card is hidden (§F)
- [ ] Tap, hold, and double-tap actions follow the standard HA action configuration, and a camera drag beyond the threshold never fires one (§G)
- [ ] Locks, alarm panels, and garage, gate, and door covers open more-info on tap by default (§G)
- [ ] More-info opens through the `hass-more-info` event (§G)
- [ ] Pointer targets are at least 24 by 24 CSS pixels at every zoom level (§G)
- [ ] The card fills a panel view with `height: fill`, returns the `getGridOptions` and `getCardSize` values of §H, and has no hard-coded pixel height (§H)
- [ ] Outside a panel view the dashboard scrolls over the card until the scene is activated (§H)
- [ ] Rendering stops when the card is hidden, the rendering context is released on disconnect, and a lost or refused context is handled (§H)
- [ ] The controls are operable at phone width (§H)
- [ ] The view follows the HA theme in light and dark mode (§F, §H)
- [ ] Every provisional number of §I is replaced by a measured value for a named reference device (§I)
- [ ] The editor warns when the model exceeds the budget, and the pixel ratio is capped (§I)
- [ ] No more markers and labels than the budget are shown at once (§I, §M)
- [ ] Every placement is reachable and actionable without the canvas, by keyboard, and when WebGL is unavailable; the list is reachable while the scene is shown (§J)
- [ ] State is never conveyed by colour alone, and reduced motion is honoured (§J)
- [ ] The documentation states that `/local/` is unauthenticated and what a dwelling model reveals (§K)
- [ ] The card loads no code or asset from a third-party origin at runtime (§K)
- [ ] The card is written in strict TypeScript, and its elements, editor, and controls are Lit components (§L)
- [ ] Lit and three.js are bundled; the card imports no module and uses no global of the HA frontend (§L)
- [ ] Every frontend element used by tag name is guarded and has a working fallback (§L)
- [ ] Markers, labels, and controls are DOM elements styled by HA theme variables; no text or icon is drawn into the WebGL scene (§L)
- [ ] The scene uses three.js `WebGLRenderer`, `GLTFLoader`, `OrbitControls`, and clipping planes, with three.js pinned to an exact version (§L)
- [ ] Meshopt-compressed models load; Draco and KTX2 are not supported (§L)
- [ ] The entry module contains no three.js code, and the scene module is loaded only when a card instance connects (§L)
- [ ] All modules are served from one directory on one origin, and their compressed sizes are recorded (§L)
- [ ] Geometry and configuration logic has unit tests that run without a GPU (§L)
- [ ] Every placement belongs to a layer; the layer switcher, per-preset layers, and attention states showing through hidden layers work (§M)
- [ ] Tapping a room focuses it, and labels collapse to markers beyond the budget (§M)
- [ ] The configuration accepts exactly the keys of §N, with the stated defaults (§N)
- [ ] Quality scale marker: not part of the HA quality scale

## References

- Sources retrieved 2026-12-25.
- [R1] Home Assistant Developer Docs — Custom card (`docs/frontend/custom-ui/custom-card.md`) (P): <https://developers.home-assistant.io/docs/frontend/custom-ui/custom-card/>
- [R2] Home Assistant Developer Docs — Frontend data (`docs/frontend/data.md`) (P): <https://developers.home-assistant.io/docs/frontend/data/>
- [R3] Home Assistant Developer Docs — Registering resources (`docs/frontend/custom-ui/registering-resources.md`) (P): <https://developers.home-assistant.io/docs/frontend/custom-ui/registering-resources/>
- [R4] Home Assistant — Picture elements card (`source/_dashboards/picture-elements.markdown`) (P): <https://www.home-assistant.io/dashboards/picture-elements/>
- [R5] Home Assistant — Actions (`source/dashboards/actions.markdown`) (P): <https://www.home-assistant.io/dashboards/actions/>
- [R6] Home Assistant — Panel view (`source/_dashboards/panel.markdown`) (P): <https://www.home-assistant.io/dashboards/panel/>
- [R7] Home Assistant — Floors (`source/_docs/organizing/floors.markdown`) (P): <https://www.home-assistant.io/docs/organizing/floors/>
- [R8] Home Assistant — HTTP integration, "Hosting files" (`source/_integrations/http.markdown`) (P): <https://www.home-assistant.io/integrations/http/>
- [R9] Khronos Group — glTF 2.0 Specification, "Coordinate System and Units" (P): <https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html>
- [R10] W3C — Web Content Accessibility Guidelines 2.2, SC 2.5.8 "Target Size (Minimum)" and SC 2.5.5 "Target Size (Enhanced)" (P): <https://www.w3.org/TR/WCAG22/>
- [R11] Home Assistant frontend — `package.json` (`lit`, `typescript`, `@mdi/js`) (P): <https://github.com/home-assistant/frontend/blob/dev/package.json>
- [R12] three.js — `package.json` (version, license, module exports), `src/renderers/WebGLRenderer.js` (WebGL 2 context, `localClippingEnabled`), `src/renderers/webgl/WebGLPrograms.js` (light counts in the program parameters), `src/materials/Material.js` (`clippingPlanes`) (P): <https://github.com/mrdoob/three.js>
- [R13] three.js — addon sources `examples/jsm/loaders/GLTFLoader.js`, `loaders/DRACOLoader.js`, `loaders/KTX2Loader.js`, `libs/meshopt_decoder.module.js`, `controls/OrbitControls.js`, `renderers/CSS2DRenderer.js` (P): <https://github.com/mrdoob/three.js/tree/dev/examples/jsm>
- [R14] Home Assistant — Frontend integration, "Defining themes" (`source/_integrations/frontend.markdown`) (P): <https://www.home-assistant.io/integrations/frontend/>
- [R15] Home Assistant — Multiple dashboards, "Adding YAML dashboards" (`source/dashboards/dashboards.markdown`; `resources` under the top-level `lovelace:` key) (P): <https://www.home-assistant.io/dashboards/dashboards/>
- [R16] Home Assistant frontend — source files `src/types.ts` (`entities`, `devices`, `areas`, `floors` on `HomeAssistant`), `src/panels/lovelace/common/handle-action.ts` (`hass-more-info`), `src/data/context/index.ts` (context keys) (P): <https://github.com/home-assistant/frontend/tree/dev/src>
- [R17] Home Assistant core — `homeassistant/components/frontend/__init__.py` (the `www` directory is registered as the plain static path `/local`); cross-check for [R3], [R8] (P): <https://github.com/home-assistant/core/blob/dev/homeassistant/components/frontend/__init__.py>
- [R18] Home Assistant frontend — `src/panels/lovelace/sections/hui-grid-section.ts` (12 columns, 56 px rows, 8 px gap), `src/state/more-info-mixin.ts` (listener for `hass-more-info`), `src/panels/lovelace/ha-panel-lovelace.ts` (resources loaded once per page), `src/panels/lovelace/editor/config-elements/hui-picture-elements-card-editor.ts` (internal editor bridge); cross-check for [R1], [R4], [R15], [R16] (P): <https://github.com/home-assistant/frontend/tree/dev/src>
- [R19] three.js — documentation pages `WebGLRenderer`, `GLTFLoader`, `DRACOLoader`, `KTX2Loader`, `OrbitControls`, `CSS2DRenderer`; Migration Guide (WebGL 1 removed; shaders generated for the exact number of lights); npm registry entry `three` (0.188.0, MIT); cross-check for [R12], [R13] (P): <https://threejs.org/docs/>, <https://github.com/mrdoob/three.js/wiki/Migration-Guide>
- [R20] Home Assistant Developer Docs — cover entity (`current_cover_position`: 0 closed, 100 open; device classes), binary sensor entity (device classes) (P); developer blog "Format entity name helper", 2026-05-11 ("As of Home Assistant 2026.4") (P); Home Assistant blog "Naming things in Home Assistant", 2026-11-03 ("The friendly name is on its way out") (P): <https://developers.home-assistant.io/docs/core/entity/cover/>, <https://developers.home-assistant.io/blog/2026/05/11/format-entity-name-helper>, <https://www.home-assistant.io/blog/2026/11/03/naming-things-in-home-assistant/>
- [R21] Vite — build guide, "Library Mode" (P): <https://vite.dev/guide/build>; W3C — Understanding SC 2.5.8, cross-check for [R10] (P): <https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html>; WebGL context limits — Chromium `content/renderer/webgraphicscontext3d_provider_impl.cc` (16, Android 8, worker 4), WebKit `Source/WebCore/html/canvas/WebGLRenderingContextBase.cpp` (16, worker 4) (P): <https://github.com/chromium/chromium/blob/main/content/renderer/webgraphicscontext3d_provider_impl.cc>, <https://github.com/WebKit/WebKit/blob/main/Source/WebCore/html/canvas/WebGLRenderingContextBase.cpp>
- [R22] Trial runs for this spec, 2026-12-25, Node 22, three.js 0.188.0, Vite 8.4.6, Lit 3.3.3 — not kept in the repository: (a) `GLTFLoader.parse` of a hand-made asset: `extras` arrive in `userData`, the original node name in `userData.name`, `Wall 1` loads as `Wall_1`, a repeated name gets `_1`; (b) `MeshoptDecoder.ready` resolved with zero `fetch` calls, and the decoder module contains no URL or fetch reference; (c) a Vite library build of a Lit element that imports a three.js scene module dynamically
- `ha/lovelace-3d-home-model`
- `ha/lovelace-3d-home-model-generation`
- `ha/lovelace-card-patterns`
- `ha/lovelace-card-editor`
- `ha/lovelace-card-entity-selector`
- `ha/card-panel-sizing`
- `ha/frontend-data-api`
- `ha/lovelace-views-panels`
- `ha/lovelace-layout-antipatterns`
- `ha/upstream-docs-verification`

## Open Questions

- **Source-established frontend behaviour**: The registry fields on `hass`, the `hass-more-info` event, and the string keys of the registry contexts were read from frontend source, not from documentation; only the `states` key is documented [R1]. They can change without notice. The card falls back for the first and third and re-verifies the second.
- **`friendly_name` fallback**: The Home Assistant blog announced on 2026-11-03 a plan to deprecate the friendly name and eventually remove it, with notice ahead of a removal [R20]. §F uses the attribute only as a fallback for frontends without `formatEntityName`; the fallback has to go when the minimum HA version makes it unnecessary.
- **Frontend elements as an API**: §L allows `ha-form`, the selectors, the card container, and the icon element only behind a guard, because none is documented for this use. Open until the frontend source is read for their loading behaviour; the answer decides how often the fallback is actually shown.
- **Preview-to-editor channel**: §E requires the editor to carry its own viewport because the native preview-drag runs over an internal bridge [R18]. If the frontend opens that bridge to custom cards, the editor could drop its second viewport.
- **Fill height in a panel view**: §H requires `height: fill`. How a card learns the height that remains below the dashboard header — a CSS variable, a container query, or measurement — was not investigated.
- **WebGPU**: §L excludes the three.js WebGPU renderer. Open because WebGPU support in the webviews of the common wall-tablet apps was not investigated.
- **Authenticated model hosting**: `/local/` is unauthenticated. Which path gives a frontend-only card an authenticated asset URL — an integration-registered static path, the media source, or something else — was not investigated.
- **Measured budgets**: Every number in §I and the pool, threshold, and frame-rate defaults elsewhere are provisional. They stay open until an implementation is measured on a named reference device.
- **Follow-up spec for built cards**: §A declares TypeScript, Lit, and a bundler as exceptions for this card. `ha/lovelace-card-patterns` announces a follow-up spec for exactly these; whether §L becomes its seed is undecided.
- **Model-authoring guidance**: The structure and naming of the model are defined in `ha/lovelace-3d-home-model`. Still open is how a specific modelling tool produces such a file; that question is tracked there.
- **Placement storage scale**: Placements live in the card configuration. Whether a dwelling with several hundred placements stays manageable in dashboard YAML, or needs a separate store, is unknown without a real corpus; implicit placements from the model reduce the number but do not answer the question.
- **Plant growth and seasons**: A plant is shown at its modelled size. Binding its size or look to a growth phase or a season is not specified; the question is tracked in `ha/lovelace-3d-home-model`.
- **Skill layer**: Whether this spec is consumed by a new skill or by an extension of the existing Lovelace card scaffolding is undecided.
