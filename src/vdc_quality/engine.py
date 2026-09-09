"""Deterministic rule evaluation and release gating."""

from __future__ import annotations

from datetime import datetime
from typing import Any

Json = dict[str, Any]
BLOCKING = {"critical"}


def _time(value: str) -> datetime:
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def _fails(actual: Any, operator: str, expected: Any) -> bool:
    if operator == "exists":
        return actual is None
    if operator == "gte":
        return actual is None or actual < expected
    if operator == "equals":
        return bool(actual != expected)
    raise ValueError(f"Unsupported operator: {operator}")


def evaluate(
    elements: list[Json],
    rule_pack: Json,
    *,
    waivers: list[Json] | None = None,
    remediations: list[Json] | None = None,
    evaluated_at: str,
) -> Json:
    waiver_map = {w["finding_id"]: w for w in waivers or []}
    remediation_map = {r["finding_id"]: r for r in remediations or []}
    findings: list[Json] = []
    for element in sorted(elements, key=lambda item: str(item["id"])):
        for rule in sorted(rule_pack["rules"], key=lambda item: str(item["id"])):
            if rule.get("category") != element.get("category"):
                continue
            actual = element.get("properties", {}).get(rule["field"])
            if not _fails(actual, rule["operator"], rule.get("expected")):
                continue
            finding_id = f"{rule['id']}:{element['id']}"
            status = "open"
            disposition: Json | None = None
            remediation = remediation_map.get(finding_id)
            waiver = waiver_map.get(finding_id)
            if remediation and remediation.get("status") == "verified":
                status, disposition = "remediated", remediation
            elif (
                waiver
                and waiver.get("status") == "approved"
                and _time(waiver["expires_at"]) > _time(evaluated_at)
            ):
                status, disposition = "waived", waiver
            findings.append(
                {
                    "id": finding_id,
                    "rule_id": rule["id"],
                    "element_id": element["id"],
                    "severity": rule["severity"],
                    "owner_role": rule["owner_role"],
                    "status": status,
                    "evidence": {
                        "field": rule["field"],
                        "operator": rule["operator"],
                        "expected": rule.get("expected"),
                        "actual": actual,
                    },
                    "disposition": disposition,
                }
            )
    open_findings = [f for f in findings if f["status"] == "open"]
    if any(f["severity"] in BLOCKING for f in open_findings):
        decision = "BLOCK"
    elif open_findings:
        decision = "REVIEW"
    elif any(f["status"] == "waived" for f in findings):
        decision = "PASS_WITH_WAIVERS"
    else:
        decision = "PASS"
    return {
        "evaluated_at": evaluated_at,
        "rule_pack": {"id": rule_pack["id"], "version": rule_pack["version"]},
        "findings": findings,
        "gate": {"decision": decision, "open_count": len(open_findings)},
    }
