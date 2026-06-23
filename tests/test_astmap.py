"""Offline tests — scan a temp fixture tree, check symbols/edges/renders."""

from __future__ import annotations

import json
import tempfile
from pathlib import Path

from astmap import scan_path, to_json, to_markdown, to_mermaid

MOD_A = '''\
def b():
    return 1

def a():
    x = b()        # a -> b
    return x
'''

MOD_B = '''\
import os

class Greeter:
    def hi(self):
        return a()  # Greeter.hi -> a (cross-module, name-based)

    def bye(self):
        return 2
'''


def _fixture() -> Path:
    d = Path(tempfile.mkdtemp(prefix="astmap_"))
    pkg = d / "pkg"
    pkg.mkdir()
    (pkg / "__init__.py").write_text("", encoding="utf-8")
    (pkg / "mod_a.py").write_text(MOD_A, encoding="utf-8")
    (pkg / "mod_b.py").write_text(MOD_B, encoding="utf-8")
    return d


def test_scan_extracts_symbols():
    cmap = scan_path(_fixture())
    names = {m.name for m in cmap.modules}
    assert "pkg.mod_a" in names and "pkg.mod_b" in names
    funcs = {f.name for m in cmap.modules for f in m.functions}
    assert {"a", "b"} <= funcs
    classes = {c.name for m in cmap.modules for c in m.classes}
    assert "Greeter" in classes
    greeter = next(c for m in cmap.modules for c in m.classes if c.name == "Greeter")
    assert "hi" in greeter.methods and "bye" in greeter.methods


def test_call_edges():
    cmap = scan_path(_fixture())
    edges = set(cmap.edges)
    assert any(a.endswith(".a") and b == "b" for a, b in edges)        # a -> b
    assert any(a.endswith(".Greeter.hi") and b == "a" for a, b in edges)  # hi -> a


def test_counts():
    cmap = scan_path(_fixture())
    assert cmap.n_modules == 3        # __init__, mod_a, mod_b
    assert cmap.n_classes == 1
    assert cmap.n_functions == 4      # a, b, Greeter.hi, Greeter.bye
    assert cmap.n_edges >= 2


def test_skips_junk_dirs():
    d = _fixture()
    junk = d / "__pycache__"
    junk.mkdir()
    (junk / "evil.py").write_text("def should_not_appear(): pass\n", encoding="utf-8")
    cmap = scan_path(d)
    funcs = {f.name for m in cmap.modules for f in m.functions}
    assert "should_not_appear" not in funcs


def test_render_markdown():
    cmap = scan_path(_fixture())
    md = to_markdown(cmap)
    assert "# 🗺️ astmap" in md
    assert "## Modules" in md
    assert "Greeter" in md


def test_render_mermaid():
    cmap = scan_path(_fixture())
    mer = to_mermaid(cmap)
    assert mer.startswith("graph TD")
    assert '["a"]' in mer and "-->" in mer


def test_render_json_roundtrips():
    cmap = scan_path(_fixture())
    data = json.loads(to_json(cmap))
    assert data["stats"]["modules"] == 3
    assert any(e["to"] == "b" for e in data["edges"])
    assert "modules" in data and "edges" in data
