# Rule-pack governance

A pack has a stable ID, semantic version, and ordered-independent rules. A rule declares applicability category, property field, operator, expected value where relevant, severity, and owner role. Version `1.0.0` contains the first critical fire-rating check. Synthetic version `1.1.0` adds system and room-information checks without changing the original rule. In a real implementation, changes require domain review, fixture-based regression, changelog, effective date, and rollback retention. Never silently mutate a released pack.
