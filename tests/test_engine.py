from vdc_quality.engine import evaluate

PACK = {
    "id": "coordination-baseline",
    "version": "1.1.0",
    "rules": [
        {
            "id": "FIRE-001",
            "category": "door",
            "field": "fire_rating",
            "operator": "gte",
            "expected": 60,
            "severity": "critical",
            "owner_role": "model_author",
        },
        {
            "id": "SYS-001",
            "category": "duct",
            "field": "system",
            "operator": "exists",
            "severity": "major",
            "owner_role": "trade_coordinator",
        },
    ],
}


def test_release_gate_blocks_critical_open_finding() -> None:
    report = evaluate(
        [{"id": "EL-001", "category": "door", "properties": {"fire_rating": 30}}],
        PACK,
        evaluated_at="2026-01-15T12:00:00Z",
    )
    assert report["gate"]["decision"] == "BLOCK"
    assert report["findings"][0]["evidence"]["actual"] == 30
    assert report["rule_pack"] == {"id": "coordination-baseline", "version": "1.1.0"}


def test_passes_compliant_elements_and_skips_other_categories() -> None:
    report = evaluate(
        [{"id": "EL-002", "category": "door", "properties": {"fire_rating": 90}}],
        PACK,
        evaluated_at="2026-01-15T12:00:00Z",
    )
    assert report["findings"] == []
    assert report["gate"]["decision"] == "PASS"


def test_waiver_with_approval_and_future_expiry_allows_release() -> None:
    waivers = [
        {
            "finding_id": "FIRE-001:EL-001",
            "status": "approved",
            "approved_by": "quality_lead",
            "reason": "Temporary mock-up constraint",
            "expires_at": "2026-02-01T00:00:00Z",
        }
    ]
    report = evaluate(
        [{"id": "EL-001", "category": "door", "properties": {"fire_rating": 30}}],
        PACK,
        waivers=waivers,
        evaluated_at="2026-01-15T12:00:00Z",
    )
    assert report["findings"][0]["status"] == "waived"
    assert report["gate"]["decision"] == "PASS_WITH_WAIVERS"


def test_expired_waiver_does_not_bypass_gate() -> None:
    waivers = [
        {
            "finding_id": "FIRE-001:EL-001",
            "status": "approved",
            "approved_by": "quality_lead",
            "reason": "Expired",
            "expires_at": "2026-01-01T00:00:00Z",
        }
    ]
    report = evaluate(
        [{"id": "EL-001", "category": "door", "properties": {"fire_rating": 30}}],
        PACK,
        waivers=waivers,
        evaluated_at="2026-01-15T12:00:00Z",
    )
    assert report["gate"]["decision"] == "BLOCK"


def test_remediated_finding_records_evidence_and_allows_release() -> None:
    remediations = [
        {
            "finding_id": "SYS-001:EL-003",
            "status": "verified",
            "verified_by": "quality_lead",
            "evidence_ref": "synthetic://checks/EL-003",
        }
    ]
    report = evaluate(
        [{"id": "EL-003", "category": "duct", "properties": {}}],
        PACK,
        remediations=remediations,
        evaluated_at="2026-01-15T12:00:00Z",
    )
    assert report["findings"][0]["status"] == "remediated"
    assert report["gate"]["decision"] == "PASS"


def test_major_open_finding_requires_review() -> None:
    report = evaluate(
        [{"id": "EL-003", "category": "duct", "properties": {}}],
        PACK,
        evaluated_at="2026-01-15T12:00:00Z",
    )
    assert report["gate"]["decision"] == "REVIEW"
