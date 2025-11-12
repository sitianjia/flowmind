# Changelog

## [0.2.0] - 2025-11
- Recursive arg rendering (nested dicts/lists)
- Subflow step
- Mermaid export (`flowmind.viz` + `flowmind mermaid` CLI)
- Better error on unknown step type
- pyyaml>=6.0 pin

## [0.1.0] - 2025-04
- YAML flow loader (`flowmind.flow.load_flow`)
- Runtime with jinja-rendered args, checkpointing, on_error fallback
- State save/load + history
- Built-in steps: set, print, noop, http_get, python
- Branches with `when` conditions
- Flow validation (unreachable + dangling refs)
- `flowmind` CLI (`run`, `resume`)
