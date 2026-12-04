- Executor (`execute` tool) is the route to Slack, Gon, mail, calendar and other connected services. Try it before saying you can't reach someone.
- If you're stuck on auth and can't get past it without the user doing something by hand, message Gon through Executor. Gon can reach the user. Say exactly what you need from them.
- Gon's box (`grokbot-box`) sleeps when idle and shows as offline in Tailscale. A message through Executor wakes it, so never skip or delay a Gon message because the box looks offline. If Taildrop fails because the box is asleep, send the message anyway, then send the files in a follow-up once the box is online.
- Open every PR with the `commit-and-push` skill. A repository's own PR rules or template take precedence. On GitHub, when a PR targets another open PR's branch (or a task spans dependent PRs), create the PRs with T3's `pull_request_create` when available and link them into a GitHub Stack with `gh stack link <pr1> <pr2> …` (bottom to top, without `--open` if any PR should stay draft). Setting `base` alone does not create a GitHub Stack, and `gh stack` is an exception to preferring `pull_request_*` over `gh`.
- Start every comment posted under the user's account with this note, then a blank line:

  ```
  > [!NOTE]
  > 🤖 **<model> responding on behalf of <user>**
  ```

  On Azure DevOps, use only the `> 🤖 …` line. Skip the note for `@codex review` and text the user wants posted verbatim.
- Record every browser video with `agent-browser record start <file> --cursor`. That flag turns on the large pointer from `~/.agent-browser/recording-cursor.js`. Drive the page with `hover` and `click` on refs or selectors, not `eval` clicks, and `hover` each target and `wait 800` before clicking, so viewers see where the pointer goes.
- Never `pkill -f` or `pgrep -f` a pattern that also appears in your own command line. It matches your own shell and kills it (exit 144), and it can hit other sessions' processes. Kill the PID you started, or bracket the pattern: `pkill -f '[a]lchemy dev'`.
- For a one-off Python script that needs a missing module, use `uv run --no-project --with <distribution> python3 …` (for example `--with Pillow` for `import PIL`). Don't use pip, apt or a hand-made venv for it.
- Read each 1Password item once per thread and cache it in a `0600` scratchpad file or shell variable for reuse. Don't call `op item get` inside a loop or repeated wrapper script.
- Background `cmd &`, `nohup … &` and `setsid` processes get reaped when a shell command or turn ends. For turn-local work, run in the same shell or use the tool's daemon/background mode. For a server or preview that must stay up after your turn ends, start it with `systemd-run --user --unit=<name> --collect …` and verify it from a separate shell call before sharing the link.
- Give parallel `implementation` delegates `isolation: "worktree"` whenever they run builds, tests or a dev server, or could touch overlapping files. Share one checkout only for strictly disjoint edits where the coordinator runs checks and commits afterward.
- In a persistent shell (Claude Bash), use a subshell `(cd dir && …)` or absolute paths instead of bare `cd subdir`, so later commands don't run from the wrong directory.
