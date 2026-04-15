# Patterns

A few flow patterns I keep using.

## "Try, then fall back"

```yaml
- id: try_remote
  step: http_get
  args: { url: "https://api.example.com/v1/x" }
  on_error: try_local
  next: parse

- id: try_local
  step: python
  args:
    expr: '{"cached": True, "value": 42}'
    store_as: response
  next: parse
```

## "Pipeline with checkpointing"

If any step costs money or external state, pass `checkpoint_dir`. The runtime writes `<flow>.state.json` after every step. Resume with `flowmind resume`.

## "Conditional branch on a numeric threshold"

```yaml
branches:
  - id: by_score
    cases:
      - when: "score >= 0.9"
        next: high_confidence_path
      - when: "score >= 0.5"
        next: human_review
    default: reject
```

## "Loop with a counter"

There are no loop primitives. A branch back into an earlier node is the loop. Cap with `max_steps=` on `Runtime.run` to avoid infinite loops if your termination condition is bugged.
