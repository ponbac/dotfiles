# Catch up on a project

Answer three questions across everything open in the project: what happened, what can ship, and what needs the user. This branch is read-only. It ends with a report, and the user picks what to act on.

## 1. Pick the starting point

Use the date the user gave. Otherwise, for a client project, use the last meeting with the client from the calendar. Otherwise use the user's last visit to the project. Say which one you used.

## 2. Gather

- **PRs:** list the user's open PRs, and everything merged since the starting point, live from GitHub or Azure DevOps. This list is the backbone: T3 misses PRs whose thread is settled.
- **Threads:** unsettled threads for the project (`t3_thread_list` with `projectId`, `settled:false`, `includeSubagents:false`), on this machine and on every reachable machine in `t3_environment_links`. Match them to the PRs. An open PR with no unsettled thread is **stranded**. A thread without a PR still counts: note what it's waiting for.
- **Releases:** what is deployed now, and what is merged but not deployed.
- **Client:** mail and chat since the starting point through Executor, and the notes or transcript of that last meeting (`hex meetings list` and `show`, where Hex is installed). Look for client messages the user hasn't answered, and for requests nobody has picked up.
- **Docs:** the repository's own next-steps or open-questions document, if it has one.

Name any source or machine you couldn't reach.

## 3. Give each piece of work a verdict

Run steps 1–3 of [SKILL.md](SKILL.md) for each thread with open PRs, and for each stranded PR. Pass the thread's ID to `user_messages.py`; use `t3_thread_read` for threads on other machines. A stack is one piece of work and gets one verdict.

Call a PR ready only when its checks passed on top of the current base. For a stack, that means its top PR against trunk.

## 4. Report

Use the language the user wrote in. Link every thread and PR. Leave out empty sections.

1. **Bottom line**: two sentences.
2. **Since last time**: what shipped, in terms the client would recognise, and what the client asked for or answered.
3. **Ship**: what is ready, in merge order, then what is one step away, with that step. Give a stack as its bottom and top PR, not every link.
4. **Needs you**: unanswered client messages, decisions with your recommendation first, questions to send the client, and threads waiting for an answer.
5. **Shrink, rework or drop**: with the reason, stranded PRs included.
6. **Next**: the one thing to start on.

If the user mentioned a meeting, add what to show, what to hold back and what they're likely to be asked.
