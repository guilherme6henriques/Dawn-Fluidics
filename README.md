# Gas line fitter

Browser tool that finds the fewest Swagelok fittings and tube runs needed to join a gas line's components (cylinder, regulator, relief valve on a tee, filter, MFC, valves, hoses, feedthrough).

## Layout
- `app/index.html` – the whole tool: UI, schematic, solver (Dijkstra over end-connection states, DP over component choices).
- `app/catalog.json` – Swagelok catalogue extract: 316 SS fittings up to 1/2 in. / 12 mm, filters, relief valves (with set-pressure windows and spring kits), check and ball valves, regulators, standard hoses, with web prices.
- `data/` – raw scrape (compact text) the catalogue is built from.
- `tools/build_catalog.py` – rebuilds `catalog.json` from `data/` (`cd tools && python3 build_catalog.py`, run from the folder holding the data files).
- `tools/smoke_test.js` – headless check with jsdom (`npm i jsdom`, then `node tools/smoke_test.js` from `app/`).

## Run locally
`cd app && python3 -m http.server 8000`, then open http://localhost:8000. Saved lines fall back to the browser's localStorage outside claude.ai.

## Data provenance
Prices were read on 3 Dec 2026 from products.swagelok.com while signed in to Swagelok Nederland, taken as excluding VAT. Re-scrape before ordering.

## Limits
Pressure ratings and oxygen cleaning are not checked; R3A/R4 spring kits are added per chosen window and should be dropped if the valve ships with that spring.
