"""Export a flow to Mermaid for visualization."""
from __future__ import annotations

from .flow import Flow


def to_mermaid(flow: Flow) -> str:
    lines = ["graph TD"]
    # nodes
    for n in flow.nodes.values():
        label = f"{n.id}[\"{n.id}\\n({n.step})\"]"
        lines.append(f"    {label}")
    for b in flow.branches.values():
        lines.append(f"    {b.id}{{\"{b.id}\"}}")
    # edges
    for n in flow.nodes.values():
        if n.next:
            lines.append(f"    {n.id} --> {n.next}")
        if n.on_error:
            lines.append(f"    {n.id} -.error.-> {n.on_error}")
    for b in flow.branches.values():
        for when, nxt in b.cases:
            lines.append(f"    {b.id} -- \"{when}\" --> {nxt}")
        if b.default:
            lines.append(f"    {b.id} -- default --> {b.default}")
    return "\n".join(lines)
