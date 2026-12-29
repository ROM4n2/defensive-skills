# Hook installation and host behavior

Skills, Git hooks and agent Stop integrations are separate. Inspect the effective Git hook path, existing hook chain and host configuration. Check the installed CLI's help and preview `dfs-cli install --dry-run` with the intended target and agent. Confirm that existing hooks will still run and that failures propagate before applying a change.

A project-local Stop integration may write tracked files. Review the proposed diff and the rollback path. Do not replace a team's hooks to work around a failure. Verify the active hook from the intended host, not just the presence of a file.

## Pi Stop integration

Where supported, preview `dfs-cli install --agent pi --dry-run`. Installation writes a project extension. Check project trust and reload extensions or restart the session. Under the `dfs-stop/1` protocol, inspect the final DFS verdict. A zero process exit can accompany a blocked or unavailable verdict. A missing verdict is unverified.

## Receipt boundaries

If a repository requires a Stop receipt, targeted feedback cannot substitute for one. The executing agent can use `dfs-cli run` for a missing final-tree receipt. Use `dfs-cli receipt` to inspect uncertain state. Do not invoke Stop to probe status. Host failures and missing hooks can leave enforcement unavailable even when no error reaches the agent. Check the repository's required CI independently.
