"""Validate a Flow at load time."""
from __future__ import annotations

from .flow import Flow


def validate(flow: Flow) -> list[str]:
    """Return a list of human-readable problems. Empty list = ok."""
    issues: list[str] = []

    if not flow.entry:
        issues.append("flow has no entry node")
    elif flow.entry not in flow.nodes and flow.entry not in flow.branches:
        issues.append(f"entry '{flow.entry}' is not a defined node")

    # unreachable + dangling references
    all_ids = set(flow.nodes) | set(flow.branches)
    referenced: set[str] = {flow.entry} if flow.entry else set()

    for n in flow.nodes.values():
        for ref in (n.next, n.on_error):
            if ref:
                referenced.add(ref)
                if ref not in all_ids:
                    issues.append(
                        f"node '{n.id}' references unknown id '{ref}'")
    for b in flow.branches.values():
        for _, nxt in b.cases:
            referenced.add(nxt)
            if nxt not in all_ids:
                issues.append(
                    f"branch '{b.id}' case references unknown id '{nxt}'")
        if b.default:
            referenced.add(b.default)
            if b.default not in all_ids:
                issues.append(
                    f"branch '{b.id}' default references unknown id '{b.default}'")

    unreachable = all_ids - referenced
    for u in sorted(unreachable):
        if u != flow.entry:
            issues.append(f"node '{u}' is unreachable")

    return issues


class FlowValidationError(Exception):
    def __init__(self, issues: list[str]) -> None:
        super().__init__("\n  - " + "\n  - ".join(issues))
        self.issues = issues


def validate_strict(flow: Flow) -> None:
    issues = validate(flow)
    if issues:
        raise FlowValidationError(issues)
