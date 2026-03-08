"""Execute a Flow against a State, with optional checkpoint persistence."""
from __future__ import annotations

import time
from pathlib import Path
from typing import Any, Optional

from jinja2 import Environment

from .flow import Flow, Node
from .registry import build
from .state import State


_env = Environment()


def _truthy_expr(expr: str | None, state: State) -> bool:
    if expr is None:
        return True
    t = _env.from_string("{{ " + expr + " }}")
    val = t.render(**state.as_dict())
    return val.strip().lower() not in {"", "false", "0", "none", "null"}


def _render_args(args: dict[str, Any], state: State) -> dict[str, Any]:
    """Jinja-render string values in args (recursively for nested dicts/lists)."""
    def _walk(v: Any) -> Any:
        if isinstance(v, str) and "{{" in v:
            return _env.from_string(v).render(**state.as_dict())
        if isinstance(v, dict):
            return {k: _walk(x) for k, x in v.items()}
        if isinstance(v, list):
            return [_walk(x) for x in v]
        return v
    return {k: _walk(v) for k, v in args.items()}


class Runtime:
    def __init__(self, flow: Flow, state: Optional[State] = None,
                 checkpoint_dir: Optional[str | Path] = None) -> None:
        self.flow = flow
        self.state = state or State()
        self.checkpoint_dir = Path(checkpoint_dir) if checkpoint_dir else None
        if self.checkpoint_dir:
            self.checkpoint_dir.mkdir(parents=True, exist_ok=True)

    def _checkpoint(self, node_id: str) -> None:
        if not self.checkpoint_dir:
            return
        self.state["_last_node"] = node_id
        self.state.save(self.checkpoint_dir / f"{self.flow.name}.state.json")

    def _resolve_branch(self, node_id: str) -> Optional[str]:
        br = self.flow.branches[node_id]
        for when_expr, nxt in br.cases:
            if _truthy_expr(when_expr, self.state):
                return nxt
        return br.default

    def run(self, max_steps: int = 100) -> State:
        node_id = self.state.get("_resume_at") or self.flow.entry
        self.state["_resume_at"] = None
        steps = 0

        while node_id is not None:
            if steps >= max_steps:
                raise RuntimeError(f"max_steps={max_steps} exceeded — "
                                   f"infinite loop at {node_id}?")

            # branch?
            if node_id in self.flow.branches:
                self.state.append_history({"node": node_id, "kind": "branch"})
                node_id = self._resolve_branch(node_id)
                continue

            node = self.flow.nodes.get(node_id)
            if node is None:
                raise KeyError(f"flow refers to unknown node: {node_id}")

            # guard
            if not _truthy_expr(node.when, self.state):
                self.state.append_history(
                    {"node": node_id, "kind": "skipped", "reason": "when"})
                node_id = node.next
                continue

            args = _render_args(node.args, self.state)
            try:
                step = build(node.step, **args)
            except KeyError as e:
                raise KeyError(
                    f"node '{node_id}' references unknown step type: {e}"
                ) from None

            t0 = time.perf_counter()
            try:
                out = step.run(self.state)
            except Exception as e:
                elapsed = (time.perf_counter() - t0) * 1000
                self.state.append_history({
                    "node": node_id, "kind": "error",
                    "step": node.step, "error": f"{type(e).__name__}: {e}",
                    "elapsed_ms": elapsed,
                })
                if node.on_error:
                    node_id = node.on_error
                    continue
                raise
            elapsed = (time.perf_counter() - t0) * 1000

            if out:
                self.state.update(out)
            self.state.append_history({
                "node": node_id, "kind": "ran", "step": node.step,
                "elapsed_ms": elapsed,
                "outputs": list(out.keys()) if out else [],
            })
            self._checkpoint(node_id)
            steps += 1
            node_id = node.next

        return self.state

    def resume(self, from_node: Optional[str] = None,
               max_steps: int = 100) -> State:
        if from_node:
            self.state["_resume_at"] = from_node
        return self.run(max_steps=max_steps)
