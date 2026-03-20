# Handoff: Port Florence + Nordic Renderers into MapGen

## Context

We've been developing new colorful map art styles in `C:\prettymapp\glcollective\` using prettymapp as a prototyping ground. Two styles are now approved and ready for production. They need to be integrated into the main MapGen project at `C:\MapGen_GLcollective\` to leverage its existing city list, batch rendering, Etsy/Gelato fulfillment, and mockup pipeline.

## Two Styles to Port

### 1. Florence Style (city block mosaic)

**Source:** `C:\prettymapp\glcollective\florence_style.py`
**Poster composer:** `C:\prettymapp\glcollective\compose_florence.py`

This is a completely separate renderer — does NOT use prettymapp's Plot class. Uses osmnx directly. The technique:

1. Fetch street network via `ox.graph_from_address()`
2. `polygonize()` (from `shapely.ops`) on the unified street geometries → creates a polygon for every enclosed city block
3. Each block gets a random color from a 10-color palette
4. Fetch landuse/natural/leisure polygons separately → random palette colors, rendered ON TOP of blocks (larger zones override the mosaic)
5. Fetch water separately → rendered as cream (`#F0EBE1`) for contrast
6. Streets rendered as thin cream lines (`#F0EBE1`) on top of everything

**Approved palette ("florence"):**
```python
["#E8760A", "#F5A623", "#F4A68C", "#4ECDC4", "#2C3E50", "#BDC3C7", "#7A9E6B", "#C0392B", "#D4752A", "#4A6A5A"]
```

**Poster layout:**
- Cream bg (`#F0EBE1`), equal margins top/sides (5% of width)
- Map fills top ~83%
- Bottom: full-width color swatch bar (varied widths per color), city name large lowercase right-justified, state/country smaller underneath
- Font: Switzer Bold (`C:/Users/kimme/Downloads/Switzer_Complete/Switzer_Complete/Fonts/WEB/fonts/Switzer-Bold.ttf`)
- Text color: `#2C3E50`

**Key settings:**
- `bg_color`: `#E8760A` (dominant palette color — fills edge gaps outside street network)
- `water_color`: `#F0EBE1`
- `street_color`: `#F0EBE1` (must match water)
- DPI: 300, Size: 16x20 for production
- Radius: 8000m for full city extent

**Known issue:** Paris (and other European cities with dense OSM landuse tagging) can look monotone because large landuse polygons dominate. All polygon coloring is random — no semantic type-based assignment.

### 2. Simple Nordic (monochromatic street network art)

**Source:** `C:\prettymapp\glcollective\favorites.py` (SIMPLE_NORDIC config)
**Rendering:** Uses prettymapp's `Plot` class, but the actual rendering is simple enough to port as raw osmnx + matplotlib.

The technique:
- Solid color background (`#3A5A78` steel blue)
- Buildings hidden (same color as bg, zorder 1)
- Streets as white lines (the primary visual element)
- Water as white (negative space)
- Parks/woodland as slightly different shade (`#4A7A6A` blue-green)
- Reduced street widths — residential at 0.5, service/footway/pedestrian/cycleway zeroed out
- Railways removed via `preprocessing.remove_railways()`

**Poster layout:** White margin, city name + state right-justified at bottom (uses MapGen's existing `compose.py` layout, NOT the Florence composer)

**Key settings:**
- `bg_color`: `#3A5A78`
- Parks: `#4A7A6A`
- Streets/water: `#FFFFFF`
- Reduced street widths (see `SIMPLE_STREETS` in `favorites.py`)

## Integration Plan

### Recommended approach: Add as new render modes in MapGen's engine

1. **Copy `florence_style.py` → `MapGen/engine/florence_renderer.py`**
   - Strip out prettymapp imports (it doesn't use any)
   - Adapt to use MapGen's geocoding utils and cache system
   - The core function signature should match what `renderer.py` expects

2. **Copy `compose_florence.py` → `MapGen/engine/florence_text_layout.py`**
   - Or integrate into existing `text_layout.py` as a new layout mode
   - Needs the Switzer Bold font copied to `MapGen/fonts/`

3. **Add theme JSONs**
   - `themes/florence.json` — palette colors, water/street/bg colors
   - `themes/nordic.json` — bg, parks, street colors, reduced widths
   - Add a `"renderer"` key to distinguish: `"renderer": "florence"` vs default

4. **Modify `renderer.py`**
   - Add dispatch logic: if `theme.get("renderer") == "florence"`, call `florence_renderer.render()` instead of the normal OSM layer pipeline
   - Similar for nordic

5. **Everything else works unchanged:**
   - CLI: `python cli.py --location "New York" --theme florence --size 16x20`
   - Batch: `python scripts/batch_seo_render.py` (just add florence/nordic to the theme list)
   - City list, sizes, Etsy integration, mockups — all reusable
   - Crop masks (circle, heart, house) should work if applied after the map render

### What to watch out for

- **Florence does NOT use MapGen's `fetch_all_osm_data()`** — it fetches its own data via `ox.features_from_address()` and `ox.graph_from_address()`. These are cached by osmnx but in a different cache than MapGen's.
- **Florence uses `polygonize()` which can be slow** at large extents — DC at 8000m generates 86k blocks. Memory management matters.
- **Nordic could use MapGen's existing `fetch_all_osm_data()`** with most layers hidden, but it's simpler to just fetch street network + water + parks directly.
- **Never overwrite output files** — always use unique names/versions.
- **The Switzer Bold font** is currently in Downloads — should be copied to `MapGen/fonts/Switzer-Bold.ttf` for stability.

## Files to Read

| Source file | Purpose |
|---|---|
| `C:\prettymapp\glcollective\florence_style.py` | Florence renderer — polygonize, palettes, full render function |
| `C:\prettymapp\glcollective\compose_florence.py` | Florence poster layout — swatch bar, typography |
| `C:\prettymapp\glcollective\favorites.py` | All approved theme configs (Nordic, Warm V3A, Florence) |
| `C:\prettymapp\glcollective\test_batch_production.py` | Example of how both renderers are called for batch production |

## Test Renders

Production-quality test renders (300 DPI, 8000m, 16x20) are at:
`C:\prettymapp\glcollective\output\TestBatch\`
- `florence_dc_poster.png`, `florence_balt_poster.png`, `florence_pgh_poster.png`, `florence_ams_poster.png`
- `nordic_dc_poster.png`, `nordic_balt_poster.png`, `nordic_pgh_poster.png`, `nordic_ams_poster.png`
