"""Render a CodeMap as JSON, a Markdown summary, or a Mermaid graph."""

from __future__ import annotations

import json
import re

from .model import CodeMap

_MERMAID_NODE_CAP = 60


def to_dict(cmap: CodeMap) -> dict:
    return {
        "root": cmap.root,
        "stats": {
            "modules": cmap.n_modules,
            "classes": cmap.n_classes,
            "functions": cmap.n_functions,
            "edges": cmap.n_edges,
        },
        "modules": [
            {
                "name": m.name,
                "path": m.path,
                "classes": [{"name": c.name, "methods": c.methods, "lineno": c.lineno}
                            for c in m.classes],
                "functions": [{"name": f.name, "qualname": f.qualname, "lineno": f.lineno}
                              for f in m.functions],
                "imports": m.imports,
            }
            for m in cmap.modules
        ],
        "edges": [{"from": a, "to": b} for a, b in cmap.edges],
    }


def to_json(cmap: CodeMap) -> str:
    return json.dumps(to_dict(cmap), indent=2)


def to_markdown(cmap: CodeMap) -> str:
    out: list[str] = []
    out.append(f"# 🗺️ astmap — `{cmap.root}`\n")
    out.append(f"- **{cmap.n_modules}** modules · **{cmap.n_classes}** classes · "
               f"**{cmap.n_functions}** functions · **{cmap.n_edges}** call edges\n")
    out.append("## Modules\n")
    for m in sorted(cmap.modules, key=lambda x: x.name):
        out.append(f"### `{m.name}`  ({m.path})")
        if m.classes:
            for c in m.classes:
                methods = ", ".join(c.methods) if c.methods else "—"
                out.append(f"- class **{c.name}** — methods: {methods}")
        if m.functions:
            out.append(f"- functions: {', '.join(f.name for f in m.functions)}")
        if m.imports:
            shown = ", ".join(m.imports[:12]) + (" …" if len(m.imports) > 12 else "")
            out.append(f"- imports: {shown}")
        out.append("")
    return "\n".join(out)


def _node_id(qualname: str) -> str:
    short = qualname.rsplit(".", 1)[-1]
    return re.sub(r"\W", "_", qualname) or "n", short


def to_mermaid(cmap: CodeMap) -> str:
    lines = ["graph TD"]
    nodes: dict[str, str] = {}   # id -> label
    used_edges = 0
    truncated = False
    for a, b in cmap.edges:
        aid, alabel = _node_id(a)
        bid, blabel = _node_id(b)
        if len(nodes) >= _MERMAID_NODE_CAP and (aid not in nodes or bid not in nodes):
            truncated = True
            break
        nodes[aid] = alabel
        nodes[bid] = blabel
        lines.append(f'    {aid}["{alabel}"] --> {bid}["{blabel}"]')
        used_edges += 1
    if not cmap.edges:
        lines.append("    %% no intra-repo call edges found")
    if truncated:
        lines.append(f"    %% truncated to {_MERMAID_NODE_CAP} nodes "
                     f"({cmap.n_edges - used_edges} more edges omitted)")
    return "\n".join(lines)
