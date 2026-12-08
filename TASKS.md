# Delivery tasks

- Implemented: password identity, cookie/CSRF sessions, workspace creation, membership-scoped reads, migrations, local startup, frontend, automated foundation checks.
- Next: implement the reviewed GitHub installation contract, selection, lifecycle handlers, signed and idempotent webhook processing. Validate with an owner-authorized staging GitHub App.
- Before pilot: email verification and recovery, ingress limits, audit events, security scanning, session cleanup and abuse controls, backup/restore exercise, deployment and operations review.
- Before ingestion: record queue and source retention decisions. Build a bounded worker with pinned revisions, exclusions, retries and deletion handling.
- Later: parser pilot, indexed search, hybrid model adapters, permission-filtered evidence, citation evaluation and quality budgets.
