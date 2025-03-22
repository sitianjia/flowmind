"""Flow definitions — parsed from YAML."""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Optional

import yaml


@dataclass
class Node:
    id: str
    step: str                                # registered step name
    args: dict[str, Any] = field(default_factory=dict)
    next: Optional[str] = None               # default successor
    on_error: Optional[str] = None
    when: Optional[str] = None               # jinja-evaluated boolean


@dataclass
class Branch:
    id: str
    cases: list[tuple[str, str]] = field(default_factory=list)  # (when, next_id)
    default: Optional[str] = None


@dataclass
class Flow:
    name: str
    entry: str
    nodes: dict[str, Node] = field(default_factory=dict)
    branches: dict[str, Branch] = field(default_factory=dict)
    meta: dict[str, Any] = field(default_factory=dict)

    def successors(self, node_id: str) -> list[str]:
        if node_id in self.branches:
            br = self.branches[node_id]
            out = [n for _, n in br.cases]
            if br.default:
                out.append(br.default)
            return out
        if node_id in self.nodes:
            n = self.nodes[node_id]
            return [n.next] if n.next else []
        return []

    def is_terminal(self, node_id: str) -> bool:
        if node_id in self.nodes and self.nodes[node_id].next is None:
            return True
        if node_id in self.branches:
            br = self.branches[node_id]
            return not br.cases and not br.default
        return False


def load_flow(path: str | Path) -> Flow:
    raw = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    name = raw.get("name", "unnamed")
    entry = raw.get("entry") or (raw["nodes"][0]["id"] if raw.get("nodes") else None)
    if not entry:
        raise ValueError("flow has no entry")

    nodes: dict[str, Node] = {}
    branches: dict[str, Branch] = {}

    for n in raw.get("nodes", []):
        nodes[n["id"]] = Node(
            id=n["id"], step=n["step"],
            args=n.get("args", {}), next=n.get("next"),
            on_error=n.get("on_error"), when=n.get("when"),
        )

    for b in raw.get("branches", []):
        cases = [(c["when"], c["next"]) for c in b.get("cases", [])]
        branches[b["id"]] = Branch(id=b["id"], cases=cases,
                                   default=b.get("default"))

    flow = Flow(name=name, entry=entry, nodes=nodes,
                branches=branches, meta=raw.get("meta", {}))
    return flow
