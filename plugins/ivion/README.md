# NavVis IVION for Claude and ChatGPT

Lets the assistant work in your IVION site in a Chrome window you can watch. It can:
- go to rooms and POIs
- measure objects with orthographic slices
- read real point heights
- look at a spot in the best panorama
- create or change POIs and measurements, with undo for view changes
- build site models and align datasets in a draft using dedicated workflow skills

Experimental and unsupported: tools and behavior may change between versions. The write tools change shared site data, and the assistant says what it is about to change. To hide them, turn on "Read-only" or set `IVION_MCP_READONLY=1`.

## Requirements

- IVION 12.3 or later.
- Google Chrome. If your company manages Chrome with the policy `DeveloperToolsAvailability = 2`, the tools can't drive it. Ask IT.
- For the plugin route: Node.js 22.4 or newer on your PATH. The Claude Desktop extension uses Claude's built-in Node instead.

## Install

- **Claude Code** — run `/plugin marketplace add NavVisResearch/agent-marketplace`, then `/plugin install ivion@navvis-agent-marketplace`.
- **Codex** — run `codex plugin marketplace add NavVisResearch/agent-marketplace`, then `codex plugin add ivion@navvis-agent-marketplace`.
- **Claude Desktop (regular Chat)** — install `ivion-<version>.mcpb` from the marketplace's GitHub releases under **Settings → Desktop app → Manage extensions → Advanced settings → Install Extension**.

### For your organization

Admins can upload `ivion-mcp-plugin-<version>.zip` from the GitHub releases to **OpenAI Admin Console → Plugins → Add → Upload plugin** and **Claude Organization settings → Plugins & skills → Add → Upload a plugin**. The ZIP includes the local IVION server and the ivion-mcp, ivion-site-model and ivion-align-datasets skills. Members then install `ivion` from their workspace plugins; in Cowork, run the task on your computer and share the output folder with it if Claude should open exported files.

### Direct MCP configuration

For a direct MCP configuration, extract the plugin ZIP into a directory such as `~/ivion-plugin`. Use the absolute path to the server in the environment where Codex runs, including the devcontainer where applicable. The extracted `skills/` directory contains the three skill folders if your setup loads skills separately.

```toml
[mcp_servers.ivion-direct]
command = "node"
args = ["/path/to/ivion-plugin/server/dist/ivion-mcp.mjs"]
tool_timeout_sec = 600
```

Set `IVION_CDP_URL` if Chrome is reached through a forwarded DevTools endpoint.

### Codex: longer tool timeout

The plugin's server keeps Codex's 60 s tool timeout. Most calls are much faster, but `sample_points`, `sample_points_batch`, `height_profile`, large `render_slice` renders and `inspect_point` can take longer. For those:
1. Keep the plugin for its skill, but disable its server.
2. Add the same bundle as a normal server, where the timeout can be set.

Both go into `~/.codex/config.toml`:

```toml
[plugins."ivion@<marketplace>".mcp_servers.ivion]
enabled = false

[mcp_servers.ivion-direct]
command = "node"
args = ["<CODEX_HOME>/plugins/cache/<marketplace>/ivion/<version>/server/dist/ivion-mcp.mjs"]
tool_timeout_sec = 600
```

`codex mcp list` shows the plugin's path. Update `<version>` after plugin updates.

## First use

1. Ask for something about your site. The assistant calls `ivion_open_browser`, and needs your IVION URL once (the extension takes it from its settings).
2. A **separate Chrome window** opens, with its own profile under `~/.ivion-mcp/chrome-profile`. Log in to IVION there once; the login is kept. The window stays open between sessions, so leave it open while you work.
3. Images and data files go to `Documents/IVION MCP` unless you choose another folder.

### Your everyday Chrome instead (optional)

Set "Browser" to `attach` (extension settings) or `IVION_BROWSER=attach`. In Chrome 144 or newer:
1. Open `chrome://inspect/#remote-debugging`.
2. Turn on "Allow remote debugging for this browser instance". This switches off again when Chrome restarts.
3. Click Allow when Chrome asks about the connection.

Chrome shows "controlled by automated test software" while connected.

## Settings (environment variables)

| Variable | Meaning |
| --- | --- |
| `IVION_URL` | IVION instance URL (otherwise remembered from `ivion_open_browser`) |
| `IVION_BROWSER` | `auto` (default: a Chrome already listening on 127.0.0.1:9222, else its own window), `launch`, `attach`, `cdp` |
| `IVION_CDP_URL` | DevTools endpoint for `cdp`, e.g. `http://127.0.0.1:9222` |
| `IVION_CHROME_ARGS` | JSON array of flags for a newly launched MCP-managed Chrome. Replaces the default `["--disable-backgrounding-occluded-windows","--disable-renderer-backgrounding","--disable-background-timer-throttling"]`. Use `[]` for no optional flags. Quit the managed Chrome before testing a different list. For a browser started by the devcontainer host launcher, set `CHROME_EXTRA_FLAGS` on the host instead. |
| `IVION_CHROME_PATH` | Chrome executable, if not in the standard location |
| `IVION_OUT_DIR` | Base folder for relative output paths (default `~/Documents/IVION MCP`) |
| `IVION_MCP_READONLY` | `1`/`true` hides the data-changing tools |
| `IVION_TAB` | Use only this IVION tab (DevTools target id prefix or part of its URL), when several are open |
| `IVION_RESTORE` | `end` (default): view and point cloud settings go back to yours when the assistant finishes a series. `never`: a browser only the assistant uses, nothing is put back (faster) |
| `IVION_USERNAME`, `IVION_PASSWORD` | Optional, for `ivion_login` |

## Troubleshooting

- `ivion_status` reports the browser mode, endpoint, output folder, Node version and agent version.
- "Started Chrome but it opened no DevTools port": a Chrome policy blocks automation, or Chrome failed to start. The error quotes Chrome's last output, and the full output is in `~/.ivion-mcp/chrome.log`. On Linux, when the app starts the server without the desktop session's variables (Codex and ChatGPT do), the server finds the Wayland or X11 session from its sockets and uses Wayland if there is one. To force X11, set `IVION_CHROME_ARGS` to `["--ozone-platform=x11"]`.
- "IVION is not loaded": log in in the IVION Chrome window, then retry.
- Logs: Claude Desktop writes `mcp-server-*.log` to `~/Library/Logs/Claude` on macOS and `%APPDATA%\Claude\logs` on Windows.

See `THIRD_PARTY_NOTICES.md` for the open-source packages bundled into the server, and `LICENSE` for the terms of use.
