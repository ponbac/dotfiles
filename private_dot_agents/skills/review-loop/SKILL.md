---
name: review-loop
description: Review a code change with the other model in rounds until both agree. Use when the user says "review loop", says "cross-check" about a diff, commit or PR, or when another skill needs a diff gate.
---

# Review loop

You own the code and the other model reviews it. Fix what's right, push back on what's wrong, and stop when you agree or the budget ends. `second-opinion` holds the reviewer, the brief, delegation and [REVIEW-CONTRACT.md](../second-opinion/REVIEW-CONTRACT.md).

## Scope

- **Diff:** finished uncommitted or unpushed work, before `commit-and-push`.
- **PR:** a pull request, commit or commit range.
- **Skills:** the reviewer runs named skills (`refactor-pass`, `test-audit`, `thermo-nuclear-code-quality-review`) over the change. State whether it reports or applies; when it applies, it owns the checkout until it finishes.

Every round uses `role: "review"`.

## Budget

- 3 rounds. Round 1 reads the whole change. Later rounds check only changed code and open findings.
- Extend to 5 for security, permissions, auth, data loss or state and concurrency while a blocker or should stays open with evidence, or when the user asks.
- Stop early if a round returns only nits. Declined nits and comment, doc or format-only fixes need no new round.

## Steps

1. **Brief.** Follow `second-opinion` step 1. Record `git diff --shortstat` for the change.
2. **Delegate and wait.** Follow `second-opinion` steps 2 and 3, with a fresh `delegate_task` each round, `title: "Review round N: <topic>"` and `clientRequestId: "<topic-slug>-review-r<N>"`.
3. **Adjudicate.** Give every finding a verdict, as in `second-opinion` step 4. Accept what improves the code this change touches, and list improvements to unrelated code as follow-ups. Prefer the fix that deletes or narrows code. A structural improvement belongs here when it makes this change simpler, not when it adds to it. Done when every finding has a verdict and the checks pass again.
4. **Next round.** Run one when budget remains and a blocker or should is open, or behaviour changed after the last review. The brief is the original brief, plus each finding with your verdict and fix. Ask the reviewer to mark each old finding resolved or still open, and to review the code changed since last round.
5. **Stop.** You're agreed when the reviewer approves the current diff, no blocker or should is open, and you have no concern of your own. If a finding stays disputed after two replies, or the budget ends, show both sides in 2–3 lines each and let the user decide. A budget that ran out is not approval.
6. **Trim.** Compare the diff with step 1's size, leaving out generated files. If review made it more than about 20% bigger, start one fresh `delegate_task` with Fable (`role: "review"`, `clientRequestId: "<topic-slug>-trim"`). Give it the goal, the original size, the diff and every accepted finding with its fix. Ask what is overly defensive or more than the goal needs: guards for cases that don't happen, tests that repeat each other, tolerances and retries nobody asked for, helpers with one caller. It must leave alone any fix for a bug someone reproduced. Adjudicate its list, remove what you agree with, and run the checks again. If the trim changed behaviour, have the reviewer confirm that part. This doesn't count as a round.
7. **Report.** Give the rounds, the model, a findings table with verdicts, what changed, the diff size before review, after it and after the trim, and any gaps in coverage. End with this line, which `commit-and-push` carries into the PR:

   `Reviewed with review-loop: <N> rounds with <model>. Verdict: <approved, or what stayed open>.`
