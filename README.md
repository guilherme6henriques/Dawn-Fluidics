# Gas Line Fitter V1.1

**New here? Read [GETTING_STARTED.txt](GETTING_STARTED.txt): step-by-step from downloading the ZIP to running the app.**

Browser tool that finds the fewest Swagelok fittings and tube runs needed to join a gas line's components (cylinder, regulator, relief valve on a tee, filter, MFC, valves, hoses, feedthrough).

## Layout
- `app/index.html` – the whole tool: UI, schematic, solver (Dijkstra over end-connection states, DP over component choices).
- `app/catalog.json` – Swagelok catalogue extract: 316 SS fittings up to 1/2 in. / 12 mm, filters, relief valves (with set-pressure windows and spring kits), check and ball valves, regulators, standard hoses, with web prices.
- `data/` – raw scrape (compact text) the catalogue is built from.
- `app/dawn-logo*.png`, `app/favicon.png` – Dawn Aerospace logo (dark-sidebar version and original).
- `data/swagelok_specs.txt` – Cv, pressure rating, orifice and cracking pressure read from each valve, check-valve, regulator, filter and hose product page.
- `tools/add_flow_data.py` – merges those specs and the filter water-flow data (catalogue MS-01-92) into `catalog.json`.
- `tools/build_catalog.py` – rebuilds `catalog.json` from `data/` (`cd tools && python3 build_catalog.py`, run from the folder holding the data files).
- `tools/smoke_test.js` – headless check with jsdom (`npm i jsdom`, then `node tools/smoke_test.js` from `app/`).

## Run locally
`cd app && python3 -m http.server 8000`, then open http://localhost:8000. Saved lines fall back to the browser's localStorage outside claude.ai.

## Pressure along the line
Steady gas flow at constant temperature; density from the Peng–Robinson equation of state (N₂O at 50 bar is far from ideal). Inlet: a typed pressure or N₂O saturation pressure at the gas temperature (ESDU 91022 correlation). Mass flow in mg/s, g/s, sccm or slm (standard: 0 °C, 1 atm).
- Valves, check valves, regulators: Swagelok's gas Cv formula, choked at Δp = p₁/2; check valves add their cracking pressure. Cv from the product pages.
- Filters: no Cv is published, so Δp = a·Q·(µ/µwater) + b·Q²·(ρ/ρwater) is fitted to the catalogue's water-flow points; the laminar term dominates at thruster flows.
- Tube runs and hoses: Darcy–Weisbach in 40 steps (laminar 64/Re, Haaland otherwise), density updated each step; corrugated hoses ×2.5 friction, bore 75 % of nominal (estimate).
- Fittings: K = 0.2 (straights), 0.75 (elbows), 0.4 (tee run) at the smallest bore of their ends.
- Regulators hold their set pressure while the inlet is above it (and their Cv allows); the first flow controller is the control point: the line is solved forward from the inlet to it and backward from the end pressure to it, and the difference is the pressure available to the controller.
- Not modelled: Joule–Thomson cooling (large for N₂O across the regulator), two-phase flow, regulator droop. It is a sizing estimate.

## Saved lines and versions
Saved documents carry `v` (format version) and `app`. `migrate()` in index.html upgrades older documents when they are loaded (v1: line only; v2: line plus flow conditions), drops pinned parts that left the catalogue, and is the one place to extend when the format changes. Storage keys are never renamed. Export/Import writes a portable `{format:"gas-line-fitter", v, lines:[...]}` file.

## Data provenance
Prices were read on 3 Dec 2026 from products.swagelok.com while signed in to Swagelok Nederland, taken as excluding VAT. Re-scrape before ordering.

## Limits
Pressure ratings and oxygen cleaning are not checked; R3A/R4 spring kits are added per chosen window and should be dropped if the valve ships with that spring.

## Changes
- **V1.1** – Gaskets for male ISO parallel (RS) ends are added to the parts list automatically (FKM, Buna or all-metal, under Solver settings; saved with the line). "R tapered male into G parallel female" is now off by default, so a G port gets an RS fitting and its gasket. Saved lines from V1.0 load unchanged.
- **V1.0** – Introduction tab and guided tour, Dawn logo, pressure along the line, versioned saves with Export/Import.
