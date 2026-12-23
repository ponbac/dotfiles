---
name: full-stop
description: 'Build with the other model as gatekeeper, and stop before the merge. Use when the user says "full stop" or "full-stop draft", says "crossbuild" (`finish: push` means `draft`), asks for the Astra/Opus "review and second opinion way of working", or a brief requires it.'
argument-hint: "[draft] [astra|opus|neon|fable|sol]"
---

# Full stop

You build. The other model checks your work at the plan and the diff. You own the work until the PR is ready for the user to merge. Never merge, enable auto-merge, or push to the default branch. Repeat steps 1–5 for each PR when the work spans several.

A model named in the request ("full-stop neon", "Astra as reviewer") is the reviewer in steps 1 and 4. Otherwise `second-opinion` picks it.

**Stack limit.** Before starting a sixth PR on top of five unmerged ones, stop and ask. Report which PRs are ready, how big the stack is against the goal, and whether you recommend merging, shrinking or going on. This holds even when an approved plan or a `/goal` lists more PRs, unless the user gave a number or already told you to go past the limit.

1. **Plan.** Read `AGENTS.md` and the docs relevant to the task. Write the plan: approach, files, contracts, tests and open product decisions. Run `second-opinion` on the plan and adjudicate it. This gate always runs. While `second-opinion` is running, do not start implementing the planned production changes or edit the shared checkout the reviewer is reading; use the wait only for read-only work or isolated repro/environment setup, then adjudicate the review before coding. If a real product decision remains, ask. A point the reviewer marks as the user's call is one. Proceed on everything else.
2. **Implement.** Run `refactor-pass`, then the repository's full check (for example `bun run check:all`). Report the results exactly as they came out.
3. **Prove.** Prove every change with evidence you saw in this session. For a bug, reproduce the failure, fix it, and watch the same reproduction pass. For UI and runtime behaviour, run the app and look at it, and capture screenshots of UI changes at 2× or more, cropped to include the neighbouring controls. Compare the change against those controls, not the element alone. Green mocked tests don't prove the user experience. If you can't prove a change, ask the user.
4. **Diff gate.** Run `review-loop` with a fresh reviewer. Its brief includes the plan-round findings and your responses. Alongside round 1, start a **Jamon pass**: a `delegate_task` with no `target`, so it uses your model, `role: "review"` and the same scope. It applies `jamon-apply-engineering-principles` to the change and reports findings without editing. Wait for both, then adjudicate their findings together in `review-loop`'s step 3.
5. **Publish.** Run `commit-and-push`. Link every PR with `link_pull_request`. When the work spans dependent PRs on GitHub, link the chain into a GitHub Stack with `gh stack link` (see `gh-stack`, bottom to top, preserving each PR's draft/ready state) in addition to `link_pull_request`. With `draft`, go to step 7.
6. **Babysit.** Run `babysit` up to the point of merging. Tell the user when CI and the Codex PR review are clean, and leave the merge to them.
7. **Report.** Give the PR URLs, the checks that ran, your proof, each review round and what it changed, the decisions you made for the user, and any open decisions. This report goes to the user, not into the PR description.

## Asking the user

Ask only when you can't continue alone: a real product decision remains, you can't prove the change, the merge gate can't pass, or the next step deletes data, touches production or goes outside the repo. Use the question tool. If the user is away, also message Gon. Decide everything else yourself and list those decisions in the report.
