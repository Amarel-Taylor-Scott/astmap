# 🗺️ astmap

[![CI](https://github.com/Amarel-Taylor-Scott/astmap/actions/workflows/ci.yml/badge.svg)](https://github.com/Amarel-Taylor-Scott/astmap/actions/workflows/ci.yml)
![python](https://img.shields.io/badge/python-3.10%2B-blue)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

**A deterministic codemap of a Python repo — built with stdlib `ast`, zero dependencies.**

`astmap` walks a directory, parses every `.py` with Python's own `ast`, and emits a
map of **modules, classes, functions, imports, and intra-repo call edges** as
**JSON**, a **Markdown** summary, or a **Mermaid** call graph. No type inference,
no network, no dependencies — just the AST.

Great for getting your bearings in an unfamiliar codebase, feeding repo structure
to an LLM, or dropping a call graph into your docs.

## Install

```bash
pip install -e .
```

## Quick start

```bash
astmap stats path/to/repo                 # quick counts
astmap scan path/to/repo                  # Markdown summary (default)
astmap scan path/to/repo --json --out map.json
astmap scan path/to/repo --mermaid --out graph.mmd
```

Example (`astmap scan astmap --mermaid`):

```mermaid
graph TD
    cli_cmd_scan["cmd_scan"] --> scan_path["scan_path"]
    cli_cmd_scan["cmd_scan"] --> to_markdown["to_markdown"]
    cli_main["main"] --> build_parser["build_parser"]
    render_to_json["to_json"] --> to_dict["to_dict"]
```

## What it extracts

| Thing | How |
|-------|-----|
| Modules | dotted name from the path (skips `__init__`) |
| Classes & methods | top-level `ClassDef` + its function defs |
| Functions | top-level `FunctionDef` / `AsyncFunctionDef` |
| Imports | `import` / `from … import …` targets |
| Call edges | each function body's `Call`s to a `Name`/`Attribute` whose simple name matches a repo-defined function/method |

Skipped automatically: `.git`, `__pycache__`, `node_modules`, `dist`, `build`,
`.venv`/`venv`, `*.egg-info`, `site-packages`, and other tooling dirs.

## Use it as a library

```python
from astmap import scan_path, to_json, to_mermaid

cmap = scan_path("path/to/repo")
print(cmap.n_modules, cmap.n_functions, cmap.n_edges)
print(to_mermaid(cmap))
```

`scan_path` returns a `CodeMap(modules=[ModuleInfo...], edges=[(caller_qualname, callee_name)...])`.

## Honest about limits

Call edges are **best-effort and name-based** (deterministic, no type inference):
an edge means "calls *something named X* that is defined somewhere in the repo."
Two functions with the same name collapse to one graph node. That's the trade-off
for being fast, dependency-free, and reproducible.

## Analog 0-100 Calibration and Multi-Silo Org Brain Integration

- **Continuous calibration**: Because `astmap` call edges are intentionally fast, name-based estimates, pair them with continuous `0-100` analog confidence calibration (`70%` default usable confidence floor) when grounding downstream agent refactors or cross-repo queries.
- **Agent discovery files**: Machine-readable agent metadata lives in [SKILL.md](SKILL.md), [llms.txt](llms.txt), and [ATTRIBUTION_AND_PRIOR_ART.md](ATTRIBUTION_AND_PRIOR_ART.md).
- **Multi-Silo Org Brain**: Combine `astmap` code maps with docs and team records in [org-brain-generator](https://github.com/Amarel-Taylor-Scott/org-brain-generator) (`v0.8.0`), or try the free Multi-Silo Org Brain and 0-100 Org Grader at [teleionlabs.com](https://teleionlabs.com/) and [app.teleionlabs.com/grader](https://app.teleionlabs.com/grader).

## License

[MIT](LICENSE) © Amarel Taylor Scott.
