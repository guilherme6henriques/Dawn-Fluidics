# Changelog – Gas Line Fitter

All notable changes to the app. Newest first.

Versions follow `MAJOR.MINOR`:
- **MINOR** (1.0 → 1.1): new features or fixes; saved lines from earlier versions still open.
- **MAJOR** (1.x → 2.0): a change that needs an upgrade step for old saves (the app still upgrades them on load; see "Save format" below).

Each entry lists the app version (`APP_VERSION` in `app/index.html`), the save-format version (`SCHEMA`), the date and the commit.

---

## V1.3 – 2026-12-04 · save format 2

### Changed
- Gaskets follow the fitting that needs one: any fitting the solver picks with a male ISO parallel (RS) end gets its gasket placed on the side of that end (downstream when the fitting goes into the next part, upstream when it goes into the previous one), in the schematic and in the parts list.
- Each gasket has a **Remove** button in the parts list (and **Put back** once removed), per place in the line. The choice is saved with the line.

### Removed
- The solver setting "R (tapered) male into Rp/G parallel female". The solver now always matches a thread with its own kind (tapered with tapered, parallel with parallel), so no setting is needed.

### Compatibility
- No change to saved lines.

## V1.2 – 2026-12-04 · save format 2

### Changed
- Gaskets now also show in the schematic: a rounded, dashed chip (e.g. "SS-2-RS-2V gasket") on the side where the RS fitting meets its port, and "+ gasket" under a picked component that has an RS end. Before, they were only in the parts list.

### Compatibility
- No change to saved lines.

## V1.1 – 2026-12-04 · save format 2 · commit `d7e0bc6`

### Added
- Gaskets for male ISO parallel (RS) thread ends are added to the parts list automatically, one per RS end, with a "+ gasket" row next to the fitting and a line in the order list (e.g. SS-200-1-2RS → SS-2-RS-2V).
- Gasket type under Solver settings: stainless with FKM inner ring (`-RS-2V`, default), Buna inner ring (`-RS-2B`) or all-metal 304L (`-RSNB-2`, 1/8 and 1/4 only). Saved with the line.
- Gasket prices (Swagelok Nederland web prices, 4 Dec 2026) in `catalog.json`, written by `tools/add_flow_data.py`.
- `app/serve.py`: local server that stops the browser from keeping old copies, so a new version shows straight after an update (`python serve.py` in the app folder).
- `CHANGELOG.md` (this file).

### Changed
- "R (tapered) male into Rp/G parallel female" is now **off** by default, so a G (ISO 228) port gets an RS fitting with a gasket instead of a tapered R fitting.

### Compatibility
- Lines saved in V1.0 open unchanged; they get the default gasket type (FKM).

## V1.0 – 2026-12-03 · save format 2 · commits `ea6117c`, `67c184c`

### Added
- Introduction tab with an animated overview and a 12-step guided tour (runs on a sample N₂O line and restores your own line afterwards).
- Dawn Aerospace logo in the sidebar and as the favicon; app named Gas Line Fitter.
- Pressure along the line: gas (N₂O, N₂, Ar, Xe, Kr, He, air), temperature, inlet pressure or N₂O saturation pressure, mass flow (mg/s, g/s, sccm, slm), end pressure, tube length per run. Shows the pressure after every part, the margin across the flow controller, and warnings (choking, relief window, pressure ratings, missing data).
- Flow data in the catalogue: Cv and pressure ratings from Swagelok product pages, filter resistance fitted to Swagelok's water-flow data (MS-01-92), hose bores.
- Per-component flow data in the card editor: regulator set pressure, MFC minimum pressure drop, Cv for your own parts, hose length and bore, tube length after a component.
- Save format version on every saved line, with automatic upgrade when it is loaded (`migrate()`).
- Export and Import of saved lines as a JSON file.
- `GETTING_STARTED.txt`: step-by-step set-up.
- In the hosted version, Export saves through the viewer's download permission.

### Removed
- "Load the N₂O example" button. The app starts with an empty line; the example lives in the tour.

### Compatibility
- Lines saved before V1.0 (format 1: components only) open and get default flow conditions.

## V0.1 – 2026-12-03 · save format 1 · commit `34592b1`

First version.
- Swagelok catalogue scrape (fittings, tees, filters, relief, check and ball valves, regulators, hoses) with web prices.
- Solver: fewest fittings and tube runs between components, exhausting all combinations; branch components on tees.
- Components in flow order with drag to reorder, Swagelok auto-pick with "Switch part…", tee styles and "Switch tee…", relief set-pressure windows with spring kits, filter thread and rating filters.
- Schematic, parts list per gap, order list.
- Saved lines (New, Save, Save as copy, Load, Delete), stored per user in the hosted version and in the browser locally.

---

## Save format

| Format (`SCHEMA`) | Since | What a saved line holds | Upgrade on load |
|---|---|---|---|
| 1 | V0.1 | `line` (components) | flow conditions set to defaults |
| 2 | V1.0 | `line`, `cond` (flow conditions, gasket type) | missing settings get defaults |

Rules for changing it:
1. Never rename or delete a storage key (`glf-saved`, `glf-line2`, `glf-cond`, `glf-cur`, the `data/users/…` collection).
2. If what a saved line holds changes shape, raise `SCHEMA` by one and add the step to `migrate()` / `migrateLine()` in `app/index.html`. Old saves are upgraded when they are loaded, never rewritten in the background.
3. New optional settings only need a default in `DEFCOND` (or in the component), not a new format.
4. Part numbers that leave the catalogue: the component goes back to automatic and a note says so.

## How to release a new version

1. Make the change in `app/index.html` (and `catalog.json` via `tools/` if the data changes).
2. Raise `APP_VERSION` in `app/index.html` and the "V1.x" label (sidebar, page title, heading). Raise `SCHEMA` only under rule 2 above.
3. Test with an export from the previous version: Import it, Load each line, check the parts list and pressure, Save again. Headless check: `cd app && node ../tools/smoke_test.js`.
4. Add an entry at the top of this file.
5. Commit, push to `main`, and tag it: `git tag -a v1.x -m "Gas Line Fitter V1.x" && git push origin v1.x`.
6. Hosted version: republish the artifact with the new `index.html` (and `catalog.json`). Everyone's saved lines stay attached to their accounts.
