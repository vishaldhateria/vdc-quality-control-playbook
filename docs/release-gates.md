# Severity and release gates

| Severity | Example consequence | Open disposition |
|---|---|---|
| critical | Life-safety information below policy | `BLOCK` |
| major | Coordination information missing | `REVIEW` |
| minor | Information completeness issue | `REVIEW` |

Verified remediation closes a finding. An approved waiver is effective only before its expiry and yields `PASS_WITH_WAIVERS` when no other findings remain. The reference keeps approver/owner as fictional roles; production authorization and tamper-evident persistence are outside scope.
