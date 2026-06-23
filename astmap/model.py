"""Data model for a code map."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class ClassInfo:
    name: str
    module: str
    methods: list[str] = field(default_factory=list)
    lineno: int = 0


@dataclass
class FunctionInfo:
    name: str
    qualname: str
    module: str
    lineno: int = 0


@dataclass
class ModuleInfo:
    name: str
    path: str
    classes: list[ClassInfo] = field(default_factory=list)
    functions: list[FunctionInfo] = field(default_factory=list)
    imports: list[str] = field(default_factory=list)


@dataclass
class CodeMap:
    root: str
    modules: list[ModuleInfo] = field(default_factory=list)
    edges: list[tuple[str, str]] = field(default_factory=list)  # (caller qualname, callee name)

    @property
    def n_modules(self) -> int:
        return len(self.modules)

    @property
    def n_classes(self) -> int:
        return sum(len(m.classes) for m in self.modules)

    @property
    def n_functions(self) -> int:
        return sum(len(m.functions) + sum(len(c.methods) for c in m.classes) for m in self.modules)

    @property
    def n_edges(self) -> int:
        return len(self.edges)
