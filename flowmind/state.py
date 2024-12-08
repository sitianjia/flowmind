"""Flow state — a serializable bag of values, plus history."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any


class State:
    """A dict-like state container, with a per-step history."""

    def __init__(self, initial: dict[str, Any] | None = None) -> None:
        self._data: dict[str, Any] = dict(initial or {})
        self._history: list[dict[str, Any]] = []

    # mapping-ish
    def __getitem__(self, k: str) -> Any:
        return self._data[k]

    def __setitem__(self, k: str, v: Any) -> None:
        self._data[k] = v

    def __contains__(self, k: str) -> bool:
        return k in self._data

    def get(self, k: str, default: Any = None) -> Any:
        return self._data.get(k, default)

    def update(self, d: dict[str, Any]) -> None:
        self._data.update(d)

    def as_dict(self) -> dict[str, Any]:
        return dict(self._data)

    # history
    def append_history(self, entry: dict[str, Any]) -> None:
        self._history.append(entry)

    def history(self) -> list[dict[str, Any]]:
        return list(self._history)

    # persistence
    def save(self, path: str | Path) -> None:
        p = Path(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps({
            "data": self._data, "history": self._history,
        }, ensure_ascii=False, indent=2))

    @classmethod
    def load(cls, path: str | Path) -> "State":
        d = json.loads(Path(path).read_text())
        s = cls(d.get("data", {}))
        s._history = d.get("history", [])
        return s
