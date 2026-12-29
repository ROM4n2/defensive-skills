# Migration and recovery

Decide from the database engine and version, table size, write traffic, tolerated downtime and active readers. Check lock acquisition as well as execution time. A fast metadata change can wait behind a long transaction and block later writers.

## Mixed deployments

Trace an old writer against the new schema and a new writer followed by rollback to the old reader. If either fails, keep a compatible representation until old readers, queued jobs and rollback candidates no longer need it. Adding a field before retiring the old one may be sufficient. If both are written, identify which is authoritative and how partial writes recover.

## Backfills

- Consider deriving the value on read when that is accurate and cheap. A similarly named timestamp may describe a different event. Preserve unknown values when no trustworthy source exists.
- Bound work by a stable key and distinguish missing values from valid empty ones. Avoid overwriting concurrent updates. Make an interrupted batch safe to replay.
- Advance a checkpoint only when every affected dimension is complete. A row ID alone may skip unfinished groups. Reconcile identities and values, including writes that arrived during the scan. Equal counts can hide substitutions.

## Recovery

Test interruption, resume and rollback on representative data. Identify the last reversible state before a destructive switch. A backup is useful only if it can be restored within the required window and later writes are accounted for. Obtain independent evidence for the candidate before relying on it in production.
