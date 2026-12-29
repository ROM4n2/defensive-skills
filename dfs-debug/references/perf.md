# Measure the same work

Choose the user-visible cost first. For a slow command, isolate time spent discovering work, starting processes, running checks and waiting on locks. Record a baseline before changing code.

Use the same workload, revision of the test data, toolchain, configuration and measurement boundary. Separate cold starts from warm runs. Alternate comparable samples when drift or jitter could explain the difference. Show the spread when it matters.

- **CLI**. Separate invocations, child processes, selected scope and cache reuse. Compare actual checks and outputs. Skipping necessary work can look faster. Measure unchanged, invalidated and unknown-input cases when optimizing selection.
- **Database**. Compare plan estimates with row counts and timing under realistic selectivity. Inspect scans, sorts and lock waits. Execution-based plans can run the query, including writes. Use an isolated fixture for those.
- **Concurrency**. Separate CPU profiles from blocking traces. Instrumentation can change scheduling, so validate user-visible latency without it.

Report the before and after values, relevant conditions and any change in correctness or resource use. If the gain is within noise, say so.
