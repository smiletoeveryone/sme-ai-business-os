# Security audit — preliminary static review
Baseline: a95e69bc22b4ecc6179226f1218d5626c2c0c996 (main). 2026-12-08.
Scope: repository tree, core API, agent, LINE, auth, database, inventory, reporting, tests, CI, deployment and initial migration. No credentials reproduced. This is NOT a complete scanner report or production certification.

| ID | Severity | Evidence | Remediation |
|---|---|---|---|
| SEC-001 | High | sme/security.py authenticate; sme/db.py Account | Add token expiry, revocation, rotation and OIDC; test invalid/expired tokens |
| SEC-002 | High | sme/line.py process sends serialized report to external channel | Deny sensitive data egress by default; test channel policy |
| SEC-003 | High | sme/agent.py ask posts raw question to configured model URL | Enforce approved endpoint/model and data classification before inference |
| SEC-004 | High | sme/db.py, initial migration: no RLS visible | Add tenant-scoped DB roles and RLS; real PostgreSQL negative tests |
| SEC-005 | High | sme/line.py commits event before processing | Durable inbox with retry/status; test crash recovery and deduplication |
| SEC-006 | High | .github/workflows/ci.yml lacks security scan steps | Add history secret scan, dependency audit, SAST and image scan |
| SEC-007 | High | sme/api.py and sme/agent.py lack rate and token limits | Add atomic quotas and bounded execution |
| SEC-008 | High | GitHub branch metadata reports main protected=false | Configure required review/checks and prohibit force pushes |
| SEC-009 | Medium | Dockerfile installs unpinned uv; mutable base image tag | Pin build tooling and image digest; generate SBOM |
| SEC-010 | Medium | initial migration imports live ORM metadata | Freeze migration definitions and test upgrades |
| SEC-011 | Medium | inventory writes lack idempotency key | Add unique tenant-scoped request ID and concurrency tests |

Positive controls: HMAC LINE signature, one-time link code, typed tool allowlist, tenant filters, loopback Compose port, non-root container, scope checks, audit records, locked dependency install.
Unverified: historical secret alert validity, full Git history, vulnerability database, branch rulesets, runtime tests, deployment and network policies. Do not infer compromise or a clean scan. If a real secret is found, revoke/rotate before history cleanup; never publish the value.
Required release evidence: Gitleaks history report (redacted), pip-audit, Bandit/Semgrep, Trivy image scan, PostgreSQL isolation tests, security regression tests and approved risk exceptions. No scanner has been executed in this review.
