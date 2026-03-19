# Incident Response Runbook

## SLO Breach
1. Inspect `/api/v1/diagnostics` and recent telemetry snapshots.
2. Check rate-limit saturation and skill latency histograms.
3. Disable high-latency skills through policy file and redeploy.

## Security Event
1. Freeze skill execution by switching role permissions to `[]` in `policies.json`.
2. Rotate credentials via secrets manager process.
3. Validate audit log chain integrity (`audit.log`).

## Recovery
1. Restore latest PostgreSQL/Neo4j/Chroma backups.
2. Replay queue jobs with idempotency keys.
3. Run smoke e2e query test.
