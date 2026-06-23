# Changelog

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/)
and this project adheres to [Semantic Versioning](https://semver.org/).

## [0.1.0] - 2026-06-22

### Added
- Stdlib-`ast` scanner extracting modules, classes (+methods), functions, and
  imports, skipping tooling/vendored dirs.
- Best-effort, name-based intra-repo call-edge detection.
- Renderers: JSON, Markdown summary, and a Mermaid call graph (node-capped).
- `astmap` CLI: `scan` (--md/--json/--mermaid), `stats`, `version`. 7 offline tests + CI.
