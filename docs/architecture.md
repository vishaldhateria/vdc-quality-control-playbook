# Architecture

The boundary is intentionally narrow and offline. Synthetic element records enter the pure evaluation engine with a versioned rule pack. Each applicable failed rule becomes a stable `rule:element` finding carrying severity, expected/actual evidence, and an accountable role. Optional waiver and remediation records are joined by finding ID. The gate reduces effective open findings to one deterministic decision. The CLI is only an adapter for JSON input/output.

## Failure model

Malformed JSON fails at the boundary. Unsupported operators fail closed with an exception. Missing properties become evidence with `actual: null`. Expired or unapproved waivers have no effect. A critical open finding blocks release; major/minor open findings require human review.
