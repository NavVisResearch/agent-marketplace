---
name: ivion-mcp
description: Use the NavVis IVION MCP to navigate a live site, inspect panoramas and point-cloud slices, measure objects, manage POIs, or work in the IVION editors. Routes site-model authoring and dataset alignment to their workflow skills.
---

# Working in IVION

The ivion MCP drives the user's own browser tab. **They see every move**, so keep camera changes purposeful and tell them what you're doing.

## Choose a workflow

- For building, refining, or verifying site model geometry or panorama floor assignments, load the installed `ivion-site-model` skill before choosing an approach.
- For computing, reviewing, or verifying dataset alignment, load the installed `ivion-align-datasets` skill before choosing an approach.
- If the task requires both, align the scans first and then load the site-model skill. For a request that only opens or locates an editor, use the viewer reference.

Read the reference for the current task:

- [Point-cloud slices and measurements](references/point-cloud.md) for orthographic images, samples, sidecars, and heights.
- [Viewer and editors](references/viewer.md) for navigation, panoramas, viewports, style, overlays, and locating or selecting tree rows.
- [POIs, measurements, and inventories](references/records.md) for viewing or editing records and building roombooks.

## Getting started

1. Call `ivion_status`. When unbound, call `ivion_open_browser` to open a dedicated background tab. Pass an optional `label` on first open to identify it in Chrome. To use an existing IVION tab, pass its exact `targetId` from the status candidates. Each running MCP server keeps its own tab when the user switches tabs. Closing the server releases the tab and leaves it open. It needs the instance `url` if none is known. The URL can include `?site=…` and is remembered. Use `focus: true` only when the user asks to bring IVION forward. App startup, camera moves, and captures temporarily emulate focus on the owned tab while another tab can stay selected. If the frame check fails, ask the user to select the IVION tab and leave its window unminimised before retrying. For unattended captures on macOS, keep the Mac and display awake.
2. By default the tools use **a separate Chrome window with its own profile**, not the user's everyday browser. If `ivion_open_browser` says the app hasn't loaded, or `ivion_status` shows user `guest`, ask the user to log in in that window, then check again. The login is kept for later sessions.
3. **Expired login.** `ivion_status` reports `auth.sessionExpired`. Ask the user to log in again in Chrome or use `ivion_login` with configured `IVION_USERNAME` and `IVION_PASSWORD`. Supply both optional credential inputs or omit both. The server uses supplied inputs for this login only, and they remain in the client's tool history. Retry after the login succeeds.
4. **Files.** Relative `outDir` paths land in the output folder that `ivion_status` reports (by default `~/Documents/IVION MCP`). For repeated slices, pass `outDir` to `render_slice` to receive paths and coordinate metadata only. Omit it when you need the image inline for visual review. Before a workflow that reads an export, check that the client can access that folder. Tell the user where files are. If you can only read files in folders the user shared with you, ask them to share that one.
5. Before sampling and after a reconnect, confirm the active site or draft ID and the expected IDs from `list_datasets`.

## Domain facts

- **Coordinates.** Site coordinates in metres, **z up**. All tools take and return `{x, y, z}` in this frame.
- **Site model.**
  - Hierarchy: BUILDING › FLOOR › ROOM. `search_site_model` matches names by case-insensitive substring. Omit `query` to list entities, use `parentId` for direct children, and set `withPolygon` for outlines. Results include IDs, paths, area (m²), volume (m³), Z bounds, centres and attributes where available.
  - **Inheritance.** A floor or room may have no outline of its own. It then inherits its parent's outline and area, as in the IVION UI; the tool marks this with `inheritsOutlineFrom`. Values come from IVION's own site-model entities, so they match what the user sees.
  - **Missing ≠ zero.** If a field is absent, the model doesn't state it. Say that, and never claim "no area set" from a missing field.
  - `zMin`/`zMax` describe the model volume. For object heights above the walking surface, use the surface measured by `render_slice` (`floor.used`, `boxBottomAboveFloor`).

## Working with drafts

- Call `get_instance_info` to confirm the active site, user and permissions before writes. `list_sites` can find another site. `open_site` changes the URL and view, resets modes and clears undo history.
- `get_site_draft {siteId}` checks the single draft allowed per published site without navigating. `create_site_draft` returns the existing draft or creates one for the active published site, reports whether it already existed, and leaves the view in place. Use `open_site_draft` to switch to it. Run write verification on a separate test site with a disposable draft.
- `get_site_draft_changelog` shows the publish dialog's tracked changes. Publish and discard act on the entire draft, including edits made outside the MCP. Repeat the same arguments for a pending operation.
- If `discard_site_draft` returns `awaiting_unsaved_changes`, respond in IVION or pass `discardUnsavedChanges: true` to discard the editor edits as well as the draft. Use the same flag up front when the requested discard includes any unsaved edits.

## Etiquette for write tools

`create_*`, `update_*` and `delete_*` change shared site data that other users see.
- Before writing, say what you will create or change.
- Never delete what you didn't create unless the user explicitly asks.
- For tests, prefix titles with something recognisable and clean up afterwards.

## View changes

- View tools run one at a time. Parallelise queries to save time.
- End a series of slices or point reads with `exit_slice_view` to restore appearance, quality and view. Restore temporary viewer changes with `undo_view_changes` unless the user asked to leave them visible.
