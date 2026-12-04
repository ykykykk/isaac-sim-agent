# isaac-sim source

`plugins/isaac-sim/` is the installable bundle; `.agents/plugins/marketplace.json`
registers it. Edit source and reinstall through Codex, rather than editing caches.
Preserve user changes, Git history and external native/MCP dependencies. Keep
consumer data and credentials outside this repository. Choose checks proportional
to the change. Publishing requires user authorization.

- Preserve live-stage, composition, binary-layer, unit/axis, semantic-label and authored-state contracts. Do not bundle consumer USD layers or texture libraries.
