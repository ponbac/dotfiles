---
name: catch-up
description: Get the user back into old work, and check that it's still the right size before more is spent on it. Use when the user says "catch up" or "catch me up", for this thread or for a named project, or asks to rebase or resume work that has sat for days.
---

# Catch up

The user is back after time away and has forgotten the details. Give them a **verdict** on the work and a brief they can read in 15 seconds.

If they named a project, or asked about several threads, follow [PROJECT.md](PROJECT.md) instead. The steps below are for this thread. Adapted from Theo Browne's `tstack` under the MIT licence in [LICENSE](LICENSE).

Verdict first, rebase second. Porting a stack that should have been cut down is the expensive mistake here, so the user's branch stays untouched until step 3 is done, also when the request was "rebase".

## 1. Recover the goal

Run `scripts/user_messages.py` from this skill's directory. It prints everything the user wrote in this thread, which `/compact` may have dropped from your context. If it finds nothing, page through `t3_thread_read` from `afterPosition=-1`.

Write down the goal in one sentence, in the user's own words, and every later message that changed it. Later messages win. When the user picked an option ("B", "do all of these"), look up what it said in `t3_thread_read`. An agent's plan, issue or PR description is not the goal, unless the user approved it, for example with `/goal Execute <plan>`. Then the plan's outcome is part of the goal, and step 3 holds the size against both.

## 2. Check what is true now

Fetch origin and read the live state of the PRs with `gh`, or `az repos pr` on Azure DevOps. T3's saved PR status can be days old. Establish:

- each PR's state, checks, unresolved comments, and place in its stack;
- what landed on the base branch since the work diverged, in the same files or solving the same problem;
- whether someone else's PR now covers the goal;
- the size, from `git diff --numstat <merge-base> <tip>`: lines added and removed without generated files, lockfiles and fixtures, with tests counted separately. Measure a stack as a whole, from trunk to its top PR;
- whether it still works on the current base. GitHub compares a stacked PR with its parent only, and a merge without conflicts can still break types, lint or tests. If the base moved, merge it with the tip in a disposable worktree and run the repository's fast checks there.

## 3. Give a verdict

Hold the size against the goal from step 1. Would the user, having read only that sentence, expect a change this big? Name what they never asked for: extra subsystems, settings, guards for cases that don't happen, tests that repeat each other.

- **DONE**: merged, or the goal is met some other way.
- **KEEP**: the goal stands, the change fits it, and the rebase is mechanical.
- **SHRINK**: the goal stands, but you can name a substantial part it doesn't need.
- **REWORK**: the goal stands, but the base moved so far that rebasing means rewriting.
- **DROP**: clear evidence that the goal is gone or covered elsewhere.

When both SHRINK and REWORK apply, say SHRINK and mention the rewrite. When DROP is a close call, choose another verdict. Age and effort already spent count for nothing in either direction.

## 4. Act on it

"Catch up" authorizes rebasing this thread's own branches with `--force-with-lease`, closing its PRs under DROP as described below, cleaning up what it started, and settling it. Merging, releasing and deploying need their own request.

- **KEEP**: if the base moved, rebase with the steps under "Rebase without losing intent" in [modernize](../modernize/SKILL.md) and fix what the trial merge broke. For a stack, rebase all of it. Then carry on with whatever else the user asked for.
- **SHRINK** or **REWORK**: change nothing yet. Propose the smallest version that meets the goal on today's base: what stays, what goes, its rough size, and what the user would lose. If they already asked for something simpler, build that version with `full-stop`.
- **DROP**: close this thread's own PRs with a one-line reason when the repository belongs to the user's GitHub account. In every other repository, and always on Azure DevOps, recommend closing and wait for a yes, since teammates see it. Leave other people's PRs alone.
- **DONE**: nothing to change.

After DROP or DONE, stop the dev servers, watchers, previews and temporary databases this thread started. Identify each by its recorded handle (task ID, unit name, PID whose command line you checked), never by port or name pattern. Leave uncommitted work in place and mention it. Call `unwatch_pull_request` for watched PRs.

## 5. Brief

Write it after step 4, so it describes the result. Plain language, no commit list. Lead with the verdict and its reason, then:

- **What this is**: one sentence on the problem and why it still matters.
- **Where it is**: PR link, what works, size, checks and review state.
- **What's left**: at most three points, including any question that has been waiting for the user.
- **Next step**: one action or one decision, your recommendation first.

Settle the thread with `t3_thread_organize` as the last tool call only after DONE, or a DROP where every close succeeded. Otherwise leave it in the inbox.
