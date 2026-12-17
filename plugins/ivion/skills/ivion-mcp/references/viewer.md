# IVION viewer and editor controls

Use this reference for [3D captures](#capture-the-current-view), [editor location](#open-the-site-model-editor-and-focus-on-a-floor), [viewport framing](#frame-the-editing-viewports), [panoramas](#panoramas), and [dataset appearance](#change-dataset-appearance).

## Capture the current view

- **`pick`** works on pixels of the last `capture_view` image. Depth picking hits the *front-most* surface, e.g. the table top in front of the chair you meant. Confirm with a slice before you rely on the point.
- **`capture_view`** captures the whole 3D canvas. Read the label before the image or check `view.renderModes` for panoramas, point clouds or Gaussian splats. A split editor can show more than one mode. Check `get_view_state` before capturing, and use `set_view_mode` in the viewer or `set_editor_viewports` in the editors to choose the view you need.
- The capture contains WebGL content without the app UI. `maxPx` defaults to 1280 and `waitMs` to 10 seconds for the target panorama to fade in and its tiles to sharpen. Supply `imageId` or `datasetId` when you need to verify which panorama rendered. Read `panorama.status`: `rendered` confirms it, `notShown` means the current capture has no panorama, and `loadFailed` or `timeout` can leave a blurred or previous image. Check `waitingFor` on timeout. See [image file options](point-cloud.md#slice-geometry-styles-and-files) for larger outputs and sidecars.
- `get_view_state` also reports the camera, panorama ID, crop state, share URL and site-model location. `pick` returns the picked site's coordinates and containing room or floor.

## Open the Site Model Editor and focus on a floor

1. Check the active site and its draft with `get_site_draft`. A site can have at most one draft. Create a draft with `create_site_draft` if the requested site has none. For write verification, use a separate test site with a disposable draft. Open the intended draft with `open_site_draft`, then call `open_site_model_editor {draftId}`.
2. Find the floor with `get_data_tree {tree: "site_model_editor", scope: "all"}`. Match its name and building using `parentId`. Use the returned draft row’s `nodeId`.
3. Use `set_data_tree {tree: "site_model_editor", action: {type: "locate", nodeId}}` to center the editor using IVION’s Locate action. To show or select the row in the tree, call `reveal_row` or `select` separately. Pass the same target and row ID for each action.

Leave the editor focused when opening or locating it is the requested result.

Call `get_data_tree` without a target to discover mounted trees and with a target to see its native rows and actions. Other targets include `alignment`, `site_data` (the datasets in Site data), `point_cloud_cleanup`, `spatial_model_management`, and `crop_and_download`. Use `scope: "all"` for collapsed or filtered branches. Use `set_dataset` to show or hide scans.

Select, deselect and reveal take either one `nodeId` or a list of `nodeIds`. Selection uses the tree's native scope. `locate` moves the view with the row's Locate action while leaving tree selection and expansion as they were. A single reveal expands the path and scrolls to the row. Bulk reveal expands paths and keeps scroll position unless `scrollToNodeId` names a row in the batch. Reveal preserves selection and camera.

## Frame the editing viewports

Use `get_editor_viewports {draftId}` and `set_editor_viewports` in Dataset Alignment or the Site Model Editor. Pass `showMap: false` to hide the tiled map in the Top viewport. Frame orthographic panes in metres with `widthM` or `heightM` and control clipping with `depthM`. The camera guides can stay hidden while you frame a pane.

Supply at most one scale field per pane: `widthM`, `heightM`, or `metersPerPixel`. `center` is the slab centre in site metres. `depthM` is the distance between clipping planes along the viewing direction: elevation depth from above, horizontal depth in the side panes. `heightM` controls the visible elevation span of a level side pane. Side-view `rotateDeg` is relative yaw in degrees, positive clockwise when viewed from above. Read the returned width, height, depth, centre, direction and elevation bounds to check the frame.

Use `showPanosInPerspective` for the perspective pane, `fullscreen: null` to restore the four-pane layout, and `panelCollapsed` to control the right panel.

## Navigate to a place

`navigate_to {room: "<name>"}` (it animates, as in the app; pass `animate: false` when the move only prepares a screenshot or measurement). If it returns `ambiguous` or `notFound`, show the candidates (`path` is "Building › Floor › Room") and ask, or use `search_site_model` with a shorter query.

Give exactly one target to `navigate_to`: `room`, `siteModelEntityId`, `poiId`, `imageId`, or `location`. For `location`, set `forceLocation: true` to stand at that exact site point instead of snapping to a panorama. `lookAt` is a site point and `fov` is in degrees. `list_floors` follows the current building's switcher. `change_floor` moves the camera by default in panorama view. Use `moveCamera: false` to keep its position.

## Check a traced result in the scene (pipes, edges, routes)

1. **Draw it:** `draw_overlay {id, polylines}`, one polyline per traced run, with `label`s you can map back. Colour by meaning, e.g. per-segment `color` by confidence, `dash: "dashed"` for bridged gaps, `markers` for the vertices. Redraw with the same `id` after each correction. For many lines (a whole level), write them to a JSON file (the `polylines` array, vertices as `[x, y, z]`) and pass `file` instead of inline coordinates.
2. **Look from several sides:** `inspect_points` on the run's ends, junctions and a few points along it, or `inspect_point` / `capture_view`, and `render_slice` across the run. In panoramas the line is drawn on top of the photo: if it sits on the real pipe from two directions, the trace is right; from one panorama alone, a line in front of or behind the pipe looks the same. In point cloud mode, `occluded: "faint"` shows which parts are behind something.
3. **Let the user correct it:** agree on a convention, e.g. click on a wrong part of the line = "not a pipe here", shift-click anywhere = "new seed". `poll_events {types: ["click_3d"]}` gives the clicked point, `modifiers`, and `overlay` (id, polyline, label, segment, point on it) when the click was on a drawn line. With the default `clicks: "overlay"` a click on a line doesn't move the view; use `clicks: "all"` while collecting seeds, so no click does. The user sees a short fading dot at each click (amber = click, cyan = Shift-click, white centre = on a drawn line), so tell them the colours along with the convention.
4. **Clean up:** `clear_overlay` when done; `clear_overlay({clickMarkers: true})` only removes the click dots, e.g. after reading the clicks. Overlays are gone after a page reload anyway, and they are never saved to the site.

Overlay vertices accept site objects `{x, y, z}` or arrays `[x, y, z]`. Per-line styles include CSS colour, width (default 4 screen pixels), dash and opacity. `segments[i]` customises the segment from `points[i]` to `points[i+1]`. Markers default to 2.5 × line width. A single vertex draws a dot. `file` accepts an array or an object with `polylines` and optional `id`, `occluded`, and `clicks`. File and inline lines are combined, and explicit options override the file. Map overlays default to on, draw top-down above the map, and stay visible in `capture_map`.

`occluded` defaults to `show`. `faint` draws occluded segments at 30% and `hide` depth-tests them. Panoramas offer little depth for this test. `clicks: "pass"` restores normal click handling. The click mode and click marker setting persist while overlays remain. Magenta marks other modifier keys. Map clicks are outside the 3D click stream. Use `clear_overlay {list: true}` for summaries and `details: true` for per-polyline records, preferably with an `id` for large overlays. Undo applies to view settings. Clear overlays separately.

## "What am I pointing at?" / "What did I just click?"

- **Pointing:** `get_cursor_target` gives the 3D point under the user's mouse, the surface normal, the dataset and its capture date, the room, and the hovered POI or measurement. If `stale` is true, the pointer isn't over the 3D view; ask the user to hover. Then run the x-ray loop from that point.
- **Clicking:** `poll_events` returns `click_3d` with the clicked point, plus `poi_click`, `poi_open`, `floor_change` and so on. Remember `lastSeq` and pass it as `since` next time.
- A click with `picked: false` reports a view ray with `origin` and `direction`. Clicks on POI icons or measurements can produce a POI event or no 3D click. If `dialog_dismissed` reports an IVION server status warning, tell the user and include the reported `serverHealth`.

## Panoramas

- Use `navigate_to {imageId, lookAt}` to face a site coordinate from a chosen panorama. For `set_camera` and capture orientation, `lon` is azimuth in radians from site +x toward +y. Positive `lat` looks up. Multiply `inspect_points.azimuthDeg` by π/180 to use it as `lon`.

- **"How many panoramas are in <room>?"** Get the id from `search_site_model`, then `search_panoramas {siteModelEntityId}`. It returns a total and counts per dataset; dataset names come from `list_datasets`. Hidden panoramas are excluded unless `includeHidden`. Use `outDir` for all matching positions as CSV with a JSON sidecar. The inline preview defaults to 25 rows.
- **Show a spot, or check what's there in the photos:** `inspect_point {point, objectSizeM}` in one call. It starts with the panorama the app itself would pick and checks with a depth pick that the point is what's seen at the image centre; otherwise it searches the point's room, floor, the floor below (for ceilings) and then anywhere. If `visible` says not confirmed, the point is hidden from the nearby panoramas; say so instead of describing the image as if it showed the point.
- **Many spots at once** (pipe ends, junctions, labels): `inspect_points {points, objectSizeM, outDir}`. Per point it saves views from the two best panoramas that see it, from directions at least `minSeparationDeg` apart, with panorama id, dataset, distance and the viewing angle; the first `inlineMax` views come back inline too, the rest you open from the files. It moves the user's view panorama by panorama (2–5 s per point), so they can follow along. To read printing (contents, flow arrows, dimensions), use `objectSizeM` around 0.3–0.5; views with `incidenceDeg` above about 70 look at the surface edge-on, so prefer the other view. Points in `withoutConfirmedView` aren't seen from the nearby panoramas; say so.
- **Panorama nearest a point** (without moving): `closest_panorama`.

`lat` is in radians and clamps to ±85°. The panorama `imageId` and `lookAt` recipe works in the alignment perspective pane. Use `search_panoramas` with a site entity ID, dataset, and/or a point radius. `inlineTruncated` means preview rows were omitted and `truncated` means the search was incomplete. `limit` only controls inline rows. `closest_panorama` can restrict the result to the same floor.

For `inspect_point`, `visibility` defaults to `auto`. Use `nearest` for IVION's pick alone or `search` for the staged search alone. A site vector or `lon`/`lat` in `viewDir` prioritises views facing that direction. Default radius is 15 m, with 8 candidates per stage and 4 visits.

`inspect_points` ranks candidates by distance and loaded point-cloud line of sight. It verifies visits with a centre depth pick. Defaults per point are radius 15 m, 10 candidates, 6 visits, 2 views and 20° separation. `toleranceM` defaults to 0.2 m and may need to increase for pipe axes. Both inspection tools default to `objectSizeM: 1`. The batch writes `<name>-<point>-<view>.jpg` or PNG plus `<name>.json`. Point labels are included in the index. The longest side defaults to 1024 px and the first six views also return inline (`inlineMax: 0` for files only). `elevationDeg` and `azimuthDeg` describe the panorama-to-point ray. `incidenceDeg` compares the ray to the surface normal, with zero head-on. Undo returns to the view before the batch.

## Routes

`route {from, to}` takes `{siteModelEntityId}` (a room), `{poiId}` or `{location}` for each end. It returns length in metres and turn instructions. Set `draw: true` to show it, and `moveToStart: true` to move to its start. `clear_route` removes the displayed route. If it reports `available: false`, say no route could be computed.

## Coordinates from outside

`transform_coordinates`:
- `from: "EPSG:4326"` with `{x: longitude, y: latitude, z: height}`
- `from: "EPSG:25832"` and other EPSG codes
- `to: "NAVVIS:SITE"` for site coordinates, or the exact dataset CRS reported by `list_datasets`

Then `where_is` / `navigate_to` the result.

## Change dataset appearance

Use `set_dataset` in the current view with `datasetId` or `datasetIds`. Each of `visible`, `locked`, and `color` accepts a common value, or an array in the same order as `datasetIds`. Treat appearance requests such as “make all datasets red except one” as previews. Keep the preview visible for review. Use `save_datasets` with the active draft ID and the intended dataset IDs only when the user explicitly asks to save or persist dataset edits. This saves all pending metadata on the selected dataset records. Use the alignment or site-model Save tools only when the user asks to save those editor changes as well.

`list_datasets` reports capture time, CRS, device type, normals, cluster ID, visibility, colour and lock state. Supply distinct IDs from the active site for bulk changes. Lock changes follow linked clusters.

## Changing what the user sees

- **Tools:** `set_camera` (turn or `lookAt`), `change_floor`, `set_view_mode` (map or panorama primary, mini-map, panoramas / point cloud / splats), `set_data_layers` (models, POIs, measurements, planning objects, location markers), `set_point_cloud_style`, `set_dataset`, `set_map_layer`, `set_poi_type_visibility`, `highlight_pois`, `open_poi`, `show_measurement`.
- **Undo:** they are all undoable, and so is an open slice view. **Call `undo_view_changes` at the end of the task** (or `clear_highlights` for highlights only) instead of just offering to; leave changes in place only if the user asked to keep them. Changes left behind look like bugs to the user, e.g. POI labels pinned open by a highlight.

`set_point_cloud_style` takes a preset, material overrides and load quality. In alignment mode, use `target` to choose perspective, orthographic, or both. The orthographic target covers all three orthographic panes. The default keeps the perspective-first behaviour, and non-split views share the same appearance. `get_point_cloud_style` reports settings for both view types and the options IVION offers. See [rendering controls](point-cloud.md#rendering-controls-and-recovery) for material and quality units.

`set_data_layers` changes only supplied toggles and reports unavailable controls. `locationMarkers` are capture dots and `panoramaMarkers` are external panorama markers. Read `get_view_state.dataLayers` for current values. Map layers include STANDARD, SITE_MODEL, SCAN_DATA and DATASETS. Map layer, display toggles, point-cloud style and measurement presentation can update browser settings that persist until changed or undone. Omit `typeIds` in `set_poi_type_visibility` to apply to all POI categories.
