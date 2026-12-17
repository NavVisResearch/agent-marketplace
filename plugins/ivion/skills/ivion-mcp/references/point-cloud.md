# Point-cloud slices and measurements

Use this reference for [slices and capture settings](#slice-geometry-styles-and-files), [point exports](#heights-and-plans-from-the-real-points), and [fixed-scale plans](#one-big-plan-image).

## Slice geometry, styles, and files

- **`render_slice`** clips the point cloud to a box and renders **orthographic** views, so scale is uniform and true: `mmPerPx` applies anywhere in the image.
  - The image centre is the box centre.
  - The yellow rectangle is the box outline: `frameM.w × frameM.h` metres.
  - `top`: image right = box +x, image up = box +y.
  - `front`: looks along box +y. Image right = box +x, up = up.
  - `side`: looks along box −x. Image right = box +y, up = up.
  - With `yawDeg`, "box x/y" are the rotated axes.
  - **Tilted boxes.** `pitchDeg` raises the box +y end, `rollDeg` the +x end. With the default `camera: "level"` the camera is the one of the upright box: same picture, only the cut is tilted. The outline is then not a rectangle; `boxCornersPx` gives its corners and `axes` says which direction the image shows. `camera: "box"` looks along the tilted axes instead.
- **Slice inputs.** `center` is a site point and `size` is the box width, length and height in metres. `yawDeg` rotates about Z. Specify `datasetId` to isolate one scan at its working pose. IVION restores dataset visibility and the view after the isolated capture. Views default to all three and presets default to `[colored]`. Angles are in degrees. `useSiteModel` affects floor lookup and reporting. The live clip always uses the supplied box.
- To compare scans in one slice, pass `datasetIds` and optionally `datasetColors`, e.g. `{"377":"#ff0000","378":"#00ff00"}`. Use a colored or xray preset for dataset colors. With `autoActivation` enabled, IVION can show a previously hidden scan when its dataset intersects the crop box. Pass `datasetId` or `datasetIds` to capture exactly the intended scans. Read or change the global `autoActivation` setting with `get_point_cloud_style` or `set_point_cloud_style`. Captures temporarily hide site-model and dataset map overlays.
- **Slice floor measurement.** `measureFloor` defaults to true. Read `floor.method` and `floor.measurement`. Without a site-model height hint, `render_slice` searches the lower portion of the box for a horizontal surface. A skipped or unsuccessful measurement reports `disabled`, `no_floor_hint` if the box is too thin for a search without a site-model hint, or `no_clear_surface` if the search found no usable surface. Verify the estimate in a section where there may be several levels or slab faces.
- **Presets.**
  - `colored`: real RGB. Best for "what is it".
  - `xray`: density. Edge-on surfaces glow bright and face-on surfaces are faint. Shows frames, glass, wall-mounted things and hidden structure.
  - `elevation`: colour = height within the box. Good for plan sections.
  - **Precision.** Anything you measure needs full detail. `render_slice`, `sample_points` and `height_profile` load at least like the "High quality" preset (loading depth 12, 40 M points, 300 m range), whatever the user's own setting is, and keep it for the series. When a result warns that nodes "stop at the loading depth", the data is finer than that preset: repeat with `quality: {maxDepth: 14}` (or higher) before trusting millimetres. `completeShare` < 1 means the box wasn't fully loaded.
  - **Tuning.** `material` overrides any setting of the View options panel on top of the preset (opacity, brightness, colour style, point size and mode, shape, EDL, elevation range); `quality` sets range, level of detail and point budget. If `xray` is blown out (dense areas pure white), lower `material.opacity` to about 0.05–0.15 or use a smaller `pointSize`; if fine detail is missing, raise `quality.pointCountTarget` / `maxDepth`. Slice overrides stay for the whole series and are undone on `exit_slice_view`; `set_point_cloud_style` takes the same options for the user's normal view, and `get_point_cloud_style` shows the current values.
  - **Dollhouse.** `hideWallsAndCeilings: true` hides walls and ceilings by camera normals. Use it to look into rooms from outside or above. The style control applies in the main view, Mark & measure, and Crop view. Point sampling still reads all points.
- **Files.** Pass `outDir` to `render_slice`, `capture_view` or `capture_map` whenever you post-process the images (merging, measuring in code). You get lossless PNGs and a JSON sidecar per image; `pixelToSite` / `pixelToBox` map `[u, v, 1]` at pixel centres to coordinates, so you never need to work out scales by hand. Add `outline: false` for clean slice images.
- **Floor plan at scale.** Use `capture_map {center, widthM, heightM, mmPerPx, outDir}` when the active pre-rendered map layer is enough. Find or change the layer with `list_map_layers` and `set_map_layer`. `center` defaults to the user's position, and its Z picks the floor. The output shows the floor plan without app markers. Drawn overlays appear unless `overlays: false`. At fixed scale `widthM` is required and `heightM` defaults to it. Image right is site +X, image up is site +Y. Compare `nativeMmPerPx` to the requested scale to see whether IVION is interpolating. The user's map stays as it was.

### Rendering controls and recovery

- Without a fixed scale, `maxPx` defaults to 1100 for slices and 1280 for map captures. Slice `outline` defaults to true and `grid` defaults to false. Elevation colours default to the box Z range. With `mmPerPx`, the image covers the exact frame without margins or outlines. IVION stitches render tiles with a default `tilePx` limit of 4096, subject to the GPU limit. Images over 2000 px on a side require `outDir`. The output limit is 16384 px per side. Image tools default to PNG for file output and JPEG inline. `name` sets the output stem, which defaults to the tool and a timestamp.
- `material.opacity` below 1 blends points. `brightness` only affects blended points with eye-dome lighting (EDL) off. EDL forces opacity 1. `pointSize` is 0.01–10 for fixed sizing and 0.01–1 for adaptive or attenuated sizing. `material.elevationRange` sets the colour ramp's Z range. Quality uses metres for `maxDist`, octree levels for `maxDepth`, millions for `pointCountTarget`, and pixels for `minNodeSize`.
- `render_slice` and point reads leave the slice open for a series. Use `restoreView: true` for a one-off render or call `exit_slice_view` once after the series. Navigation, panorama inspection, floor or mode changes, and reset can close the slice while keeping its settings. Manually closing the slice restores overlays, and `exit_slice_view` can still restore appearance and quality. With `IVION_RESTORE=never`, exiting only closes the slice.
- Check the typed diagnostics when a capture fails or has no visible points. Where available, they include the actual render tile dimensions, renderer health, `mmPerPx`, opacity and point size. After renderer recovery, a low-opacity capture with a small tile may warrant retrying that view once at a lower `mmPerPx` with the same physical bounds and point settings. Compare actual tile dimensions. `maxPx` changes the output size. The tile limit is a ceiling, so increasing it alone may leave the render canvas unchanged. Honor requests for an exact scale. Slices show point clouds. Use a 3D capture for Gaussian splats or meshes.

## What is this / how big is it? (x-ray loop)

1. **Get a point.** Use `capture_view`, find the object, then `pick` its pixel. Or use a POI location, or a room centre.
2. **Overview slab.** `render_slice` with a box around the point:
   - Roughly 1–1.5× the object's expected size.
   - Bottom just above the floor, about 5 cm, so the floor doesn't flood the top view.
   - `views: [top, front, side]`, `presets: [colored, xray]`.
   - Find the object, and check whether it's cut off or the box holds neighbours.
3. **Align and tighten.**
   - Read the wall or object direction from the top view and re-render with `yawDeg` aligned to it. Widths are only honest along the object's axes.
   - Shrink the box so neighbouring furniture or walls don't hide the object. Use `xray` to see through a wall the object is mounted on.
4. **Measure.**
   - Read extents with `mmPerPx` and the frame edges.
   - Heights above floor = `boxBottomAboveFloor` + height within the frame.
   - Give each value with a ± (typically ±2–3 cm), and say which view it came from.
5. **Identify.**
   - Name the object and your confidence.
   - Wall-mounted objects without context are often misread (a cooker hood looked like a "tilted TV"). Look at `capture_view` and the room name before you commit.
6. **Optional: persist.** Only when the user asks:
   - `create_measurement` for a key dimension.
   - `create_poi` with the description, the dimensions and `shareUrl`.
7. **Exit once.** Call `exit_slice_view` when the series is done. Appearance and quality settings persist across `inspect_point` and `navigate_to` during the series so the same points can be reused.

## Sloped surfaces (ramps, stairs, sloped ceilings)

1. Run a `side` (or `front`) slice along the slope with an upright box, and read the angle from the image: rise over run with `mmPerPx`.
2. Re-render a thin box (5–20 cm) tilted by that angle (`pitchDeg` when the slope runs along box +y), just above the surface. The `top` view now shows the whole surface at one height above it: kerbs, handrails, steps, damage.
3. To see the cut from the original pose, keep `camera: "level"`.

## Heights and plans from the real points

`sample_points` reads the point coordinates in a box: `zmax` / `zmin` rasters give heights in site metres to the millimetre (floor levels, ceiling heights, pipe tops and bottoms, kerbs), `count` shows where there is data, `rgb` gives a plan image, and `points` writes a PLY. The PLY carries the scan's own normals (`nx ny nz`, site frame, `0 0 0` = none) when the data has them; prefer them to estimating normals yourself.
- Never derive heights from `elevation` colours in images; sample instead.
- Rows run from the box +y edge, columns from the box −x edge, like the top view; use `cellToSite` from the sidecar for coordinates.
- Check `stats.completeShare` and `warnings`: below 1, some detail was not loaded. NaN cells mean no points, not height 0.
- `sample_points` writes to `outDir`, with default stem `sample-<timestamp>`. Default outputs are `zmax`, `zmin`, and `count`. Add `rgb` for the colour of the highest point in each cell. The rasters are NumPy files with `cellToBox` and `cellToSite` in the sidecar. Binary PLY output preserves double-precision site XYZ, RGB, scan normals and the dataset index.
- Default `cellM` is 0.02 m, `maxPoints` is 5 million, and `chunkM` is 8 m. The sampler loads high-detail chunks and thins by a stride when capped. These defaults also apply per box in a batch.

## Repeatable survey captures

For many boxes, or boxes you need to reproduce later, use `sample_points_batch` with the active site's id, an `outDir` and named jobs. Close the slice view first. Pass `revision` for a draft or unpublished site, and change it when the data changes. Each box gets a `points.ply` plus `capture.json` with the dataset table and load statistics. Only complete, unthinned results (`status: unthinned`) are reused; for `sampled` (capped) or `partial` ones, raise `maxPoints`, shrink the box or adjust `quality` and repeat. If the call is interrupted or times out, repeat it with the same `outDir`: finished boxes come from the cache.

Use unique job IDs. The cache uses `capture.sha256` and keys on the site, revision, datasets, visibility, georeference and box. A source change stops the batch. Partial or sampled attempts are retained in attempt folders. Fresh boxes close their slice after capture. Cache hits leave the view alone.

## Falls and slopes (drain pipes, ramps, floors)

`height_profile` with the pipe or ramp axis as `path` (site x/y, e.g. from a `sample_points` plan) and a tight `zRange` around it.
- Pipes: `fitOn: "max"` follows the pipe top, `"min"` the bottom. Keep `halfWidthM` below the pipe radius plus a few cm, so walls and neighbours stay out.
- Report the slope as % or ‰ with the RMS residual; a residual of several cm means the corridor caught something else.
- Point coordinates are stored to about 1 mm, so slopes over less than ~1 m are not meaningful.
- Station spacing defaults to 0.05 m and corridor half-width to 0.15 m. The profile includes each station's min, max, median and count within `zRange`, and fits the median by default. Per-segment results include slope (ratio, percent, per mille, degrees), fall and RMS residual. Results up to 500 stations can be inline. Above that, pass `outDir` for JSON and CSV. Exit the slice after the series.

## Gaps: occluded or really empty? (line of sight)

Two pipe ends don't meet, or a surface has a hole: was the view blocked, or is nothing there?
1. **Observation positions:** `scan_positions` on a box around the gap, with `marginM` of a few metres (scanners stand away from what they see) and `outDir`. You get the scanner trajectory (dataset, run, seq, xyz) and the panorama positions as CSV. Not every dataset has a trajectory; then only its panoramas are known. Panoramas are only some of the positions the laser scanned from, so "no panorama sees it" is weaker evidence than "a panorama sees it and it's empty".
2. **Geometry:** `sample_points` with `points` on the same area. The PLY has `dataset_index` per point (mapped to dataset ids in the sidecar), so you can test rays against the points of the same dataset. The sidecar's `stats.pointAttributes` says whether finer attributes such as `gps-time` exist (they usually don't).
3. **Look:** `inspect_points` on the gap ends and the gap's middle shows the photos from two sides; printing on the pipes (system, flow direction) tells whether both ends belong to the same line.
4. **Test in your own code:** rays from each position to the gap. A ray that reaches the gap without hitting points first means the gap was visible, so it is really empty. Rays that all hit something on the way mean it was occluded, and the gap proves nothing.

Omit both `center` and `size` in `scan_positions` for the whole site. Use `datasetIds` to restrict the scans and `useSiteModel: false` for geometric filtering. `marginM` defaults to 0 and `stepM` to 0.25 m, which can only thin the trajectory. Runs can have gaps between them. The default includes both trajectories and panoramas. Inline results show up to `inlineLimit` rows per table (default 25), with counts. Trajectory samples follow distance travelled within each piece. Panorama samples span the returned positions in each dataset. A camera position is a discrete observation. Pass `outDir` for all collected rows in `<name>-trajectory.csv`, `<name>-panoramas.csv` and `<name>.json`. The tool leaves the view in place.

For large building-wide `sample_points` boxes, start at a coarse loading depth such as `quality: {maxDepth: 5}`, then refine smaller boxes.

## One big plan image

`render_slice` with `views: [top]`, `mmPerPx` (e.g. 5 for 1:200 at print resolution) and `outDir` renders the exact box as one PNG within the output limits. With `outDir`, the tool returns file paths and coordinate metadata only. The sidecar's `pixelToSite` maps image pixels into site coordinates. At fine resolutions (≤ 3 mm/px) the points are smaller than their spacing and look sparse. Use fixed point sizing with `pointSize` between 2 and 4. Combine with `sample_points` rasters from the same box for heights.

## Plan section (layout, furniture, "what's in this room")

Run `render_slice` on a top view over the whole room:
- Box height 0.2–0.4 m at **seat height** (floor + 0.3–0.6 m). Walls, tables, chairs and benches appear as clean outlines.
- Or use the full room height with `presets: [elevation]`. Colour then encodes height: benches, tables and counters separate nicely.
