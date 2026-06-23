"""Scan a directory of Python files into a CodeMap using stdlib ``ast`` only.

Call edges are best-effort and name-based: we collect every defined function and
method name, then for each function body look for calls to a `Name`/`Attribute`
whose simple name matches a known definition. This is deterministic and
dependency-free (no type inference), so an edge means "calls something named X
that is defined somewhere in this repo".
"""

from __future__ import annotations

import ast
from pathlib import Path

from .model import ClassInfo, CodeMap, FunctionInfo, ModuleInfo

_SKIP = {".git", "__pycache__", "node_modules", "dist", "build", ".venv", "venv",
         ".tox", ".mypy_cache", ".pytest_cache", ".ruff_cache", "site-packages"}

_FUNC = (ast.FunctionDef, ast.AsyncFunctionDef)


def _skipped(path: Path) -> bool:
    return any(part in _SKIP or part.endswith(".egg-info") for part in path.parts)


def _module_name(root: Path, file: Path) -> str:
    rel = file.relative_to(root).with_suffix("")
    parts = list(rel.parts)
    if parts and parts[-1] == "__init__":
        parts = parts[:-1]
    return ".".join(parts) if parts else file.stem


def _py_files(root: Path):
    for p in sorted(root.rglob("*.py")):
        rel = p.relative_to(root)
        if _skipped(rel):
            continue
        yield p


def _imports(tree: ast.Module) -> list[str]:
    out: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            out.extend(a.name for a in node.names)
        elif isinstance(node, ast.ImportFrom):
            mod = node.module or ""
            out.extend(f"{mod}.{a.name}" if mod else a.name for a in node.names)
    return out


def _defs(module: str, tree: ast.Module) -> list[tuple[str, ast.AST]]:
    """All function/method definitions as (qualname, node)."""
    out: list[tuple[str, ast.AST]] = []
    for node in tree.body:
        if isinstance(node, _FUNC):
            out.append((f"{module}.{node.name}", node))
        elif isinstance(node, ast.ClassDef):
            for sub in node.body:
                if isinstance(sub, _FUNC):
                    out.append((f"{module}.{node.name}.{sub.name}", sub))
    return out


def _callee(call: ast.Call) -> str | None:
    f = call.func
    if isinstance(f, ast.Name):
        return f.id
    if isinstance(f, ast.Attribute):
        return f.attr
    return None


def scan_path(root: str | Path) -> CodeMap:
    root = Path(root)
    cmap = CodeMap(root=str(root))
    all_defs: list[tuple[str, ast.AST]] = []
    defined_names: set[str] = set()

    for file in _py_files(root):
        try:
            tree = ast.parse(file.read_text(encoding="utf-8"))
        except (SyntaxError, UnicodeDecodeError):
            continue
        module = _module_name(root, file)
        mi = ModuleInfo(name=module, path=str(file.relative_to(root)))
        for node in tree.body:
            if isinstance(node, ast.ClassDef):
                methods = [n.name for n in node.body if isinstance(n, _FUNC)]
                mi.classes.append(ClassInfo(node.name, module, methods, node.lineno))
                defined_names.update(methods)
            elif isinstance(node, _FUNC):
                mi.functions.append(FunctionInfo(node.name, f"{module}.{node.name}",
                                                 module, node.lineno))
                defined_names.add(node.name)
        mi.imports = sorted(set(_imports(tree)))
        cmap.modules.append(mi)
        all_defs.extend(_defs(module, tree))

    edges: set[tuple[str, str]] = set()
    for qual, node in all_defs:
        for sub in ast.walk(node):
            if isinstance(sub, ast.Call):
                callee = _callee(sub)
                if callee and callee in defined_names:
                    edges.add((qual, callee))
    cmap.edges = sorted(edges)
    return cmap
