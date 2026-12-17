# NavVis Agent Marketplace

Experimental agent plugins from NavVis Research, for Claude Code, Codex and other agents that read plugin marketplaces. Unsupported: plugins may change or go away without notice.

## Install

- Claude Code: `/plugin marketplace add NavVisResearch/agent-marketplace`, then `/plugin install <plugin>@navvis-agent-marketplace`
- Codex: `codex plugin marketplace add NavVisResearch/agent-marketplace`, then `codex plugin add <plugin>@navvis-agent-marketplace`

Claude Desktop extensions (`.mcpb`) and organization upload ZIPs are attached to the GitHub releases.

## Plugins

| Plugin | What it does |
| --- | --- |
| [ivion](plugins/ivion/README.md) | Explore NavVis IVION sites through panoramas and point-cloud slices, manage POIs and measurements, build site models, and align datasets. |
