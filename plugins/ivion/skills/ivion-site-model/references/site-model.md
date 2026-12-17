# IVION site-model edits and files

## Propose, stage, and save geometry

- Pass `siteModel` as an array of entity edits. Use IDs for existing entities, including descendants listed at the root, and omit IDs for new ones. `children` uses the same fields recursively. If `type` is omitted for new entities, the default is BUILDING at the root, FLOOR under a building, and ROOM elsewhere. Set `type: "CUSTOM"` explicitly where appropriate.
- Omit `polygon` on an existing entity to keep its outline. Use `polygon: null` for inheritance or an explicit `{boundary, holes}` of site XY coordinates. Outline and area can be inherited. New ROOM and CUSTOM entities copy omitted Z bounds from the parent. Changing the floor later does not update room bounds. Include the intended room updates in the same proposal and preserve intentional custom room heights.
- `validate_site_model` reports IVION diagnostics and map impact. Use `details: true` to include full native entities with polygons and children. `roomsWithDifferentBounds` lists descendant rooms whose stored bounds differ from an existing floor after its bounds change. The validate, stage and save tools report it for floor-bound edits. Review each reported room's intended bounds.
- `stage_site_model` builds on the current tab's unsaved model, with the editor open or closed. Open the editor to review. Use `replace: true` only when supplying a complete replacement, since it discards other working geometry. `save_site_model` can take the same edits and `replace` flag as validation, or `siteModel: null` to save the current working model. Repeat a pending stage or save with the same arguments.

For example, stage a new room under existing floor 2083:

```json
{
  "draftId": 12345,
  "siteModel": [
    {
      "id": 2083,
      "children": [
        {
          "type": "ROOM",
          "name": "Office",
          "polygon": {"boundary": [[1, 1], [4, 1], [4, 5], [1, 5]]},
          "attributes": {"Department": "Operations"}
        }
      ]
    }
  ]
}
```

In this example the new room takes a copy of the floor's Z bounds. In an edit, IVION stores attribute values as strings. Use `null` to remove a key and omit keys to preserve them. `update_site_model_attributes` edits only attributes of an existing entity in a draft. Check attribute-write rights with `get_instance_info`.

## Site-model files and metadata

- `export_site_model` exports the full model with `ids` omitted, or the selected subtrees with `ids` supplied. It preserves geometry and inheritance and returns the file and checksum without a visible browser download. It works with `models=false`. Maps and database IDs are excluded.
- `import_site_model` takes either `siteModel` (the same entity fields as `validate_site_model`, with no IDs) or `file` (native JSON). Use `targetId` to import under an existing entity. An imported entity with the same type, geometry and Z bounds as an existing sibling merges into it regardless of name or ID. A renamed re-import updates the existing sibling.
- IVION saves the current model before validating and importing either form of input. The save can add a changelog entry even if the import later fails or there were no pending edits. The result or error reports whether the preliminary save completed. `generate_site_model` uses IVION's automatic generator and can remove maps tied to replaced floors.
- Read the floor linked to outdoors from `get_instance_info` under `activeSite.outdoorLevelName`. `set_outdoor_floor {draftId, outdoorLevelName}` saves the exact floor name immediately, or unlinks it if you pass `null`.

File paths can be absolute or relative to the MCP output folder. Repeat a pending import or generator call with the same arguments. The outdoor floor name can be set before the floor is created and is saved independently of geometry.

## Native import format

The file is an array of entities. The MCP passes its parsed JSON to IVION unchanged. For example, a room to import under a bounded floor:

```json
[
  {
    "type": "ROOM",
    "name": "Office",
    "scs_polygon": {
      "type": "Polygon",
      "coordinates": [[[1, 1], [4, 1], [4, 5], [1, 5], [1, 1]]]
    },
    "scs_z_min": 15.47,
    "scs_z_max": 20,
    "polygon_inherited": false,
    "children": [],
    "attributes": {}
  }
]
```

Use site metres and close each ring by repeating its first vertex. Additional rings represent holes. Use `polygon_inherited: true` to take the parent's outline. Set explicit `scs_z_min` and `scs_z_max` on native input under a bounded parent. Omitted native bounds are unbounded. Inline import copies omitted bounds for new rooms and custom entities. Changing a floor's Z bounds does not update its rooms. `scs_center`, `area`, `volume`, `validation_id`, and `scs_geometry_hash` can be omitted. For an existing model, use `export_site_model` to preserve its native representation.
