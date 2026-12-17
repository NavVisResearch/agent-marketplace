# IVION POIs, measurements, and inventories

## Roombook for a floor

1. `search_site_model {query: "<floor name>", type: "FLOOR"}` gives the floor id.
2. `search_site_model {type: "ROOM", parentId: <floor id>}` gives name, area, volume and z range for each room.
3. Report a table: room, area (m²), volume (m³), storey height (`zMax − zMin`, labelled as model storey height, not clear height).
4. Per-room POIs, optional: `search_pois`, then group with `where_is` on each POI location.

5. **Enrich it only when asked.** For writing measured values to room attributes, load `ivion-site-model` and follow its attribute guidance.

## POI inventory

1. Use `list_poi_types` and `search_pois`. A text query uses IVION's search and reports the containing room. Without a text query, filter by type or by `near` with `radius` in metres (default 5).
2. Group by type, and by room with `where_is`. Include id, title and location.
3. Only if the user wants to *see* the hits: `highlight_pois` them, or `open_poi` one. Highlighted POIs keep their labels pinned open, so `clear_highlights` once the user has looked. Don't highlight on your own initiative, e.g. after creating POIs.

## Manage POIs and their categories

- `get_poi` reads one POI. `create_poi` records the current view as the POI's point of view. If `typeId` is omitted, it uses the first POI type. `update_poi` can change the name, description, type or location and merges the supplied attributes. `delete_poi` permanently removes the POI.
- `list_poi_types` lists categories and their IDs, groups, icon URLs, zoom ranges and write rights. `list_poi_type_groups` also shows group translations, visibility, reusable uploaded icons and creation permissions. A new group is visible to the user's groups by default. `public: true` requires `CAN_MAKE_PUBLIC`. Groups have names and visibility. Select icons and zoom ranges on the types.
- POI and category names default to locale `en`. Use `lang` with one name, or `names` for several category translations. Translations are merged. An empty translation removes that locale.
- A type icon can be an absolute path to a square PNG, JPG or GIF of 32, 64, 128 or 256 px. An already uploaded icon URL can be reused. On update, an empty icon removes it. Use `visibilityZoomMin` and `visibilityZoomMax` to control visibility by zoom. Updating `groupId` moves the type and preserves the POIs' assignment.
- Deleting a populated type or group also deletes its POIs and any contained types. The first call without `deletePois` reports the affected records. After the user agrees, repeat with `deletePois: true`. An empty category or group is deleted immediately.

## Manage measurements and folders

- Measurements and folders belong to the signed-in user. `list_measurements` filters by part of the name or folder and returns values, coordinates, style and visibility. `list_measurement_groups` reports each folder's count, active status, and whether any measurements in it are visible. The root holds ungrouped measurements.
- `create_measurement` accepts points in site metres. Use two points for `DISTANCE_FREE_MEASUREMENT`, `DISTANCE_VERTICAL_MEASUREMENT`, or `DISTANCE_HORIZONTAL_MEASUREMENT`. Use `POLYLINE_FREE_MEASUREMENT` for a polyline, `AREA_FREE_MEASUREMENT` for polygon corners without a duplicate closing point, and `POINT_FREE_MEASUREMENT` for one point. Colour accepts CSS colour strings. The measurement goes to `groupId` or the active folder.
- `update_measurement` can edit name, note, colour, points or folder. Keep the same point count when changing coordinates. The type stays the same. Use `groupId: "root"` to ungroup. Set `active: true` on a folder to direct new measurements there, or `active: false` on the active folder to return to the root.
- `set_measurement_visibility` updates saved visibility for measurement IDs, a folder, or both. The Measurements data layer must also be on. `show_measurement` turns it on, opens the locate card and moves the view.
- `delete_measurement_group` previews a populated folder without `deleteMeasurements`. Move the contents or get the user's agreement before repeating with `deleteMeasurements: true`. An empty folder is deleted immediately.
