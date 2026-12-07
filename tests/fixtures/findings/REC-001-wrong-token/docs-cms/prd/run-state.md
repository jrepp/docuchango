## Run State

### Problem

Users lose work.

### Journeys

jny-mem-steer: The user steers active work.

### Requirements

- req-run-truthful: States stay truthful.
- req-run-origin: Inputs keep their origin.

### Acceptance Criteria

| Criterion | Journey | Result |
| --- | --- | --- |
| ac-run-cancel-race / req-run-truthful, req-run-origin | jny-mem-steer | The record keeps the actual end state. |

### Measurements and Open Questions

Measure queue wait.
