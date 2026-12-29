# TDD and discriminating tests

Use test-first development when requested or required, and prefer it for a reproducible defect without protection. An existing, relevant failing test may already supply the red case.

Start with the smallest observation that separates broken from correct behavior. A failure to import the code or reach a fixture tells you nothing about the defect. Fix the cause and check the same observation again. If the fix already exists, use a safe old-version replay, captured trace or controlled counterexample. Keep the user's working tree intact.

| False confidence | Stronger check |
|---|---|
| A cancellation future resolved | Deliver the late event after cancellation. Inspect visible state and the persisted record after restart. |
| The new encoder and decoder agree | Decode an independent protocol fixture and check emitted bytes against a known consumer. |
| A limit test always returns at most ten items | Supply eleven eligible items plus an ineligible item. Check identities, ordering and the boundary. An empty result must fail. |
| A permission check rejected the request | Show a valid request succeeds, a forbidden one fails for the intended reason and the forbidden side effect never happens. |

If a new regression passes on the broken version, inspect discovery, imports, mocks and the assertion. A deterministic barrier can expose ordering where a sleep only changes the odds. State any remaining uncertainty. Never break production code merely to obtain a red log.
