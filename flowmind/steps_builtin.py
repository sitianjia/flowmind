"""Built-in steps."""
from __future__ import annotations

import json
from typing import Any

from .registry import Step, register
from .state import State


@register("set")
class SetStep(Step):
    """Set one or more state values literally."""

    def run(self, state: State) -> dict[str, Any] | None:
        return dict(self.kwargs)


@register("print")
class PrintStep(Step):
    """Print a rendered message (good for debugging flows)."""

    def run(self, state: State) -> None:
        print(self.kwargs.get("msg", ""))
        return None


@register("noop")
class NoopStep(Step):
    def run(self, state: State) -> None:
        return None


@register("http_get")
class HttpGet(Step):
    """Tiny GET — for flows that need to call a public API."""

    def run(self, state: State) -> dict[str, Any]:
        import urllib.request
        url = self.kwargs["url"]
        timeout = float(self.kwargs.get("timeout", 10))
        with urllib.request.urlopen(url, timeout=timeout) as r:
            body = r.read().decode("utf-8", errors="replace")
        try:
            data: Any = json.loads(body)
        except json.JSONDecodeError:
            data = body
        key = self.kwargs.get("store_as", "response")
        return {key: data}


@register("python")
class PythonExec(Step):
    """Run a small inline expression; result is stored to `store_as`.

    Only `state` is in scope. No imports allowed.
    """

    def run(self, state: State) -> dict[str, Any]:
        expr = self.kwargs["expr"]
        result = eval(expr, {"__builtins__": {}}, {"state": state})  # noqa: S307
        return {self.kwargs.get("store_as", "result"): result}
