# GitHub App foundation

Generate the candidate private staging app configuration with
`python scripts/github_manifest.py https://staging.example.org`. Use your actual staging origin before registration.
The command outputs JSON locally. Metadata read is the only repository permission for listing.
The proposed callback and webhook URLs are reserved for Phase 2. Webhook delivery is disabled in the scaffold.

## Installation contract for Phase 2

1. An authenticated workspace owner starts a POST with a valid CSRF token. The API creates expiring, single-use state bound to the user, session and workspace.
2. On return, exchange a GitHub user authorization code server-side and verify that the GitHub user can administer this installation. An installation ID or redirect query alone cannot prove ownership.
3. Verify the installation belongs to the configured GitHub App. Recheck workspace role and state before linking it in one transaction. Reject replay and cross-workspace rebinding. Account for the Strict session cookie on a cross-site redirect by completing the operation through a same-site confirmation.
4. Obtain short-lived installation tokens on the server. List authorized repositories with pagination, and revalidate every selected ID. Only metadata is needed at this stage.
5. Verify webhook HMAC over raw bytes before parsing. Deduplicate accepted delivery IDs transactionally, revoke access on installation suspension/deletion, and reconcile changes before serving stale data.

The integration requires a dedicated installation, approved HTTPS callback host, server-only app credentials and a webhook signing secret. Do not store token values or callback parameters in logs.

The webhook endpoint accepts signed `ping` deliveries when the API has a server-only
`GITHUB_WEBHOOK_SECRET`. It checks HMAC-SHA256 over the raw body and returns 204.
Repeated pings have no side effects. Other signed event types receive 501 until
installation lifecycle processing is available. Keep staging delivery disabled until then.
