# VDC Quality Control Playbook

> **NOT APPROVED FOR PUBLIC RELEASE** — synthetic portfolio artifact under review.

A vendor-neutral reference implementation for converting model-quality policy into versioned, testable rules and auditable release decisions. It demonstrates the decision chain from model element through finding, evidence, owner, disposition, and release gate. It is original example code—not a representation of a deployed production system.

## Design principles

- **Version the policy:** every report identifies the exact rule-pack ID and semantic version.
- **Evidence before status:** findings retain expected and actual values.
- **Named accountability:** rules assign an accountable role, never a real person.
- **Controlled exceptions:** only approved, unexpired waivers bypass a gate; verified remediation closes a finding.
- **Risk-based gates:** open critical findings block; other open findings require review.
- **Deterministic output:** sorted inputs and JSON keys make repeated runs comparable.

## Architecture

`model-elements.json` + `rule-pack-v1.1.0.json` + dispositions → `vdc-qc evaluate` → findings and gate decision. See [architecture](docs/architecture.md), [rule-pack governance](docs/rule-pack-governance.md), and [release logic](docs/release-gates.md).

## Quick start

```bash
uv sync --extra dev
uv run vdc-qc evaluate \
  --model examples/model-elements.json \
  --rules examples/rule-pack-v1.1.0.json \
  --waivers examples/waivers.json \
  --remediations examples/remediations.json \
  --at 2026-01-15T12:00:00Z \
  --output generated/report.json
```

The synthetic example returns `REVIEW`: its critical issue is waived, its major issue remains open, and its minor issue is remediated.

## Quality gates

```bash
uv run pytest -q
uv run ruff check --no-cache .
uv run mypy --strict --cache-dir /tmp/vdc-mypy
uv run python scripts/scan_secrets.py
```

## Scope and limitations

This educational workflow evaluates small JSON fixtures in memory. It does not parse authoring formats, authenticate users, persist approvals, or replace discipline-specific review. All names, IDs, dates, and evidence are fictional.
