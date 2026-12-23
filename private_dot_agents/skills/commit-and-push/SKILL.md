---
name: commit-and-push
description: Commits the current work with a Conventional Commit message, creates a fitting branch, pushes it, then finds or creates a draft PR (and links stacked GitHub PRs into a GitHub Stack with `gh stack`). Use when the user asks to commit, branch, push, or open a PR for the current work.
---

# Commit and Push

Use this skill to prepare the current work for review: commit it, add a fitting branch, push, and ensure a draft PR exists.

## Workflow

1. **Inspect the current change.**
   - Run `git status --short --branch`, inspect `git diff --stat` / `git diff` and `git diff --cached --stat` / `git diff --cached`, and check recent context with `git log --oneline --decorate -n 5`.
   - Identify screenshots/videos intended only as PR review evidence during inspection. They are not source changes: exclude them from the commit and preserve their paths for step 7.
   - Stop if the repo has conflicts, no meaningful change, or multiple unrelated changes that should be split. Ask the user before proceeding in those cases.
   - On GitHub, when this branch sits on another open PR's branch, or when the work splits into layers where a later layer needs an earlier one merged first, publish as a real GitHub Stack via `gh-stack`. Each layer must be reviewable on its own; don't split one change just to make a stack. When T3's `pull_request_create` tool is available, you can create each PR with it (using its parent branch as `base`) and then run `gh stack link <pr1> <pr2> …` bottom to top; otherwise follow `gh-stack` instead of steps 4–6. Steps 3 and 7 and the PR description guidance still apply to each PR.

2. **Determine the remote provider.**
   - Get `origin` from `git remote get-url origin`.
   - Determine whether `origin` is a fork of another repository. For GitHub, inspect fork metadata (`gh repo view <owner/repo> --json nameWithOwner,isFork,parent,owner,name,defaultBranchRef`) and optionally compare the origin owner with the authenticated user (`gh api user --jq .login`). For Azure DevOps or other providers, compare the remote URL owner/org/project with the expected user-controlled fork when possible.
   - Do **not** ask merely because `origin` is an upstream/canonical repository or belongs to an org/user other than the authenticated user. If `origin` is not a fork, treat `origin` as the intended push remote and PR repository.
   - If `origin` is a fork, ask before creating the PR so the user can choose whether the draft PR should target the upstream parent or the fork itself. Include the source fork/repo, branch, candidate upstream base, and candidate fork base in the question.
   - Use GitHub flow when the origin is GitHub/GitHub Enterprise or `gh repo view` succeeds.
   - Use Azure DevOps flow when the origin contains `dev.azure.com` or `visualstudio.com`.
   - If the provider or CLI auth is unclear, stop and ask. Do not fall back to browser automation unless the user asks.

3. **Describe or commit using Conventional Commits.**
   - Infer a subject from the diff: `type(scope): imperative summary`.
   - Prefer types: `feat`, `fix`, `docs`, `refactor`, `perf`, `test`, `build`, `ci`, `chore`, `revert`.
   - Keep the subject concise (aim for <=72 chars), lower-case the type/scope, and use an imperative summary.
   - Say what the change means for the reader, with the outcome when you know it: `perf(server): cut websocket frame size by 70%+ with gzipping`, not `perf(server): negotiate permessage-deflate on the websocket`.
   - Add a body only when useful: why, notable implementation details, migration notes, and tests/checks run.
   - If there are staged or unstaged changes, stage the intended changes (`git add -A` only when all current changes belong in the commit, including no review-only media) and create a commit with `git commit -m "$subject"` plus additional `-m "$body"` paragraphs as needed. If there are no uncommitted changes but the branch already has unpushed commits, use the existing commit(s) and do not amend/rewrite history unless the user explicitly asks.

4. **Create or reuse a fitting branch.**
   - Derive a short branch name from the Conventional Commit subject, e.g. `feat/add-oauth-login`, `fix/handle-empty-cart`, `refactor/simplify-cache-key`.
   - Use lowercase letters, digits, `/`, `-`, and `_`; keep it short and descriptive; avoid spaces and punctuation.
   - Determine the current branch with `git branch --show-current`. If it is a fitting non-default branch, reuse it. If detached or on the default branch, create a new branch with `git switch -c <branch>`. Do not rename an existing branch or switch away from it without explicit approval.

5. **Push the branch.**
   - Before pushing, re-check that the selected remote is `origin`. Do not ask merely because `origin` is upstream/canonical; ask before pushing to a remote named `upstream`, a non-`origin` remote, or any remote whose identity is ambiguous.
   - Push only the selected branch, normally `git push -u origin <branch>`.

6. **Find or create a draft PR.**
   - Determine the target base branch from the provider default branch, not by guessing when a CLI can tell you.
   - Use the Conventional Commit subject as the PR title. Write the PR body using the PR description guidance below; do not simply copy the commit body or narrate the diff.

   **GitHub (`gh`)**
   - Determine the explicit PR target repository:
     - If `origin` is not a fork, use the origin repository and do not ask for confirmation.
     - If `origin` is a fork, ask whether to target the upstream parent repository or the fork repository before creating a PR.
   - Check for an open PR from the source branch against the selected target repository:
     - `gh pr list --repo <target-owner/target-repo> --head <source-owner>:<source> --state open --json number,title,isDraft,url --limit 10`
   - If one exists, report it and do not create another.
   - If none exists, create a draft PR using explicit repositories to avoid `gh` fork-target defaults:
     - `base=$(gh repo view <target-owner/target-repo> --json defaultBranchRef --jq '.defaultBranchRef.name')`
     - `gh pr create --repo <target-owner/target-repo> --draft --head <source-owner>:<source> --base "$base" --title "$subject" --body "$body"`
   - **Stacked PR gate:** if this PR targets another open PR's branch (not the repository default branch), link the chain into a GitHub Stack with `gh stack link <parent-pr-or-branch> <this-pr-or-branch>` (bottom to top; omit `--open` so existing draft/ready states are preserved) and confirm the stack number in its output. Setting `base` in `pull_request_create` or `gh pr create` alone does not create a GitHub Stack; `gh stack` is an explicit exception to preferring T3's `pull_request_*` tools over `gh`.

   **Azure DevOps (`az`)**
   - Ensure the Azure DevOps extension and defaults/auth are available (`az repos pr list` should work with `--detect true`, or configured org/project/repository defaults).
   - Determine the repository name when detection is unreliable:
     - `repo=$(basename "$(git rev-parse --show-toplevel)")`. In a T3 worktree that is the worktree's name, so use it only if it matches the Azure repo name, or parse the repo name from the remote URL.
     - If the repo name is known, pass `--repository "$repo"` to `az repos show`, `az repos pr list`, and `az repos pr create`. Some Azure DevOps checkouts require it even when org/project defaults are configured.
   - Check for an active PR from the source branch:
     - `az repos pr list --repository "$repo" --source-branch <source> --status active --query '[].{id:pullRequestId,title:title,isDraft:isDraft,url:url}' -o json`
   - If one exists, report it and do not create another.
   - If none exists, create a draft PR:
     - `base=$(az repos show --repository "$repo" --query defaultBranch -o tsv | sed 's#^refs/heads/##')`
     - `az repos pr create --repository "$repo" --source-branch <source> --target-branch "$base" --title "$subject" --description "$body" --draft true -o json`
   - The `url` returned by `az repos pr create/show/list` is often an API URL, not the human web URL. For a human Azure DevOps PR link, use the repository web URL plus `/pullrequest/<id>`, e.g. `https://dev.azure.com/<org>/<project>/_git/<repo>/pullrequest/<id>`.
   - If `az` cannot detect org/project/repo from the checkout, ask the user for the missing value rather than guessing.

7. **Attach review media when it adds material value.**
   - After the draft PR exists, consider screenshots or video only when they clarify UI state, visual output, animation, or an interaction that the diff and checks do not communicate well.
   - Consider only media explicitly produced or identified as review evidence for the current task. Do not scan for arbitrary media, attach merely because a file exists, or generate filler evidence.
   - A request to run this skill authorizes publishing relevant review-evidence files already identified during the task, in public and private repositories alike. Repository visibility is never a reason to skip or hold back relevant media.
   - Read [references/pr-media.md](references/pr-media.md) before publishing. Inspect each file for secrets, customer/personal data, private URLs, browser chrome, notifications, and unrelated content. Mask that data or recapture with mock data, then publish; ask only when it can't be removed without losing what the media shows. Validate type and size and prefer the smallest non-redundant set.
   - Default to one new PR comment. Do not rewrite the PR description or add media to Git.
   - GitHub: require `gh` v2.99.0 or newer and use `gh pr comment --attach`; never use undocumented upload endpoints. Reference each image in the body as `![alt](./file.png)`, since bare paths stay as literal text and the media is appended at the end, then read the posted comment back to confirm it contains no local paths.
   - Azure DevOps: use `scripts/attach-azdo.py`, which uploads through the PR Attachments REST API, creates one thread, and attempts rollback if thread publication fails. Embed images and link videos.
   - Capture repository status immediately before publication and compare it afterward. Attachment publication must not change repository state; report any difference rather than cleaning it silently.
   - If no media materially improves review, skip this step without asking and mention that no review media was attached.

8. **Final response.**
   - Report the Conventional Commit subject, branch name, push result, and PR URL/ID.
   - Report attached media (or that none added value), including any failed Azure rollback cleanup.
   - Mention any checks run or skipped.

## PR description guidance

Write for a reviewer who understands the product but has not followed the task. Prefer this structure, keeping the description proportional to the change:

1. **What and why.** Explain the observable change and the problem or motivation behind it. Where relevant, contrast before and after, give a concrete example, and link the issue or decision that establishes the intended behavior. Do not invent motivations, decisions, or references.
2. **How.** Give a brief, plain-language (ELI5-style) explanation of the solution, usually 2–4 sentences. Describe the overall mechanism and why it solves the problem, at a higher level than individual code changes. Avoid a file-by-file recap, jargon, or a second summary of the diff.
3. **Diagram — when useful.** Prefer a small Mermaid flowchart or sequence diagram when decisions, state transitions, or interactions are clearer visually. Give it a descriptive heading, such as "Decision flow". Show the relevant behavior after this PR, including important alternative paths; keep labels understandable and consistent with the implementation. Omit it for trivial changes or when it would merely repeat the prose. Use a simple text diagram if the provider does not render Mermaid.
4. **Changes — only when useful.** Add concise implementation details, noteworthy trade-offs, compatibility/migration notes, or limitations that help review. Focus on consequential details rather than listing every changed file. Omit this section if What and why / How already explain enough.
5. **Checks.** State which checks actually ran and their results, including relevant failures, warnings, and skipped checks with reasons. Distinguish automated checks from manual/in-app verification; do not imply unperformed verification. Describe important test scenarios here, or in a separate **Tests** section when that materially helps review. When `review-loop` ran, include its verdict line unchanged.

Add other sections (for example, review findings or follow-up work) only when relevant and supported by the task. Do not copy all sections from a larger example PR by default. Avoid empty headings, filler, and repeated explanations. Review media belongs in a separate comment as described in step 7.

The description describes the change, not how the session went: no run history, retries, killed or flaky runs, review-round narrative, or CI logs. Whenever you edit a PR description later (after review fixes, a rebase, or in `babysit`), rewrite it against this guidance so it describes the current diff. Never append a log.

## Guardrails

- Never rename or switch away from the current feature branch, push to a non-`origin` or `upstream` remote, create a PR from a local fork without confirming the target repository, or create a non-draft PR without explicit user approval.
- Do not create duplicate PRs for the same source branch.
- If the diff is ambiguous, security-sensitive, or contains generated/vendor-only noise, ask before choosing the message or branch.
- If the required CLI (`gh` or `az`) is missing or unauthenticated, stop with the exact command/output and ask the user to authenticate or choose another path.
- Never publish media whose relevance, provenance, or sensitivity is uncertain. Do not expose credentials in arguments, logs, comments, filenames, or attachment content.
- Do not claim Azure attachment cleanup succeeded when any rollback deletion failed.
