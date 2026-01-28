"""Retry step — wrap an inner step with retries + backoff."""
from __future__ import annotations

import time
from typing import Any

from .registry import Step, register, build
from .state import State


@register("retry")
class RetryStep(Step):
    """args:
        step: name of the inner step
        args: dict to forward
        attempts: max attempts (default 3)
        backoff_s: seconds between attempts (default 1.0)
    """

    def run(self, state: State) -> dict[str, Any] | None:
        inner_name = self.kwargs["step"]
        inner_args = self.kwargs.get("args", {})
        attempts = int(self.kwargs.get("attempts", 3))
        backoff = float(self.kwargs.get("backoff_s", 1.0))
        last_exc: Exception | None = None
        for i in range(attempts):
            try:
                return build(inner_name, **inner_args).run(state)
            except Exception as e:  # noqa: BLE001
                last_exc = e
                if i < attempts - 1:
                    time.sleep(backoff * (i + 1))
        raise RuntimeError(
            f"retry: all {attempts} attempts of '{inner_name}' failed; "
            f"last: {type(last_exc).__name__}: {last_exc}")
