# NavVis Agent Marketplace

Experimental agent plugins from NavVis Research, for Claude Desktop, Claude Code, ChatGPT Desktop (Codex) and the Codex CLI. Unsupported: plugins may change or go away without notice.

## Install

- **Claude Desktop** (Chat, Cowork and Code): open **Plugins** in the sidebar, then **Add → Add marketplace**, and enter `https://github.com/NavVisResearch/agent-marketplace`. Choose the plugin and click **Add**. If Claude shows a security warning, click **Allow anyway**.
- **ChatGPT Desktop**: select **Codex**, open **Plugins**, then the menu next to **+** → **Add marketplace**, and enter the same URL as the source. Choose the plugin and click **Connect**. Plugins run only in Codex: ChatGPT's chat doesn't load local plugins.
- **Claude Code**: `/plugin marketplace add NavVisResearch/agent-marketplace`, then `/plugin install <plugin>@navvis-agent-marketplace`
- **Codex CLI**: `codex plugin marketplace add NavVisResearch/agent-marketplace`, then `codex plugin add <plugin>@navvis-agent-marketplace`

## Plugins

| Plugin | What it does |
| --- | --- |
| [ivion](plugins/ivion/README.md) | Explore NavVis IVION sites through panoramas and point-cloud slices, manage POIs and measurements, build site models, and align datasets. |
