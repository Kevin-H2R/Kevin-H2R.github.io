---
summary: Agents review PRs and work tickets while I sleep, in sandboxes where pushing and SSH are mechanically impossible.
title: An overnight AI coworker that can't push, can't SSH, and reports at breakfast
tag: AI agents · Developer tooling · 2026
stack: Bash, Python, Codex CLI / Claude Code, git worktrees, launchd, Jira + Bitbucket (read-only)
---

## Problem

At Shuttle I review PRs and work tickets on a 10-year-old PHP platform with 24,000+ commits. Daytime is meetings and reviews. AI coding agents are good enough to do a real first pass, but nobody wants one running loose on a production codebase with prod SSH keys on the same laptop.

## What I built

A small system on my own machine:

1. **Fetch.** Every evening a job asks an agent to collect my open work from Jira and Bitbucket (read-only CLI) and write one task file per ticket or PR: business context in plain words, reviewer comments, pipeline status, suggested overnight work.
2. **Pick.** A local web page shows the backlog. I tick what should run tonight.
3. **Run.** A launchd job runs each ticked task in its own git worktree, branched from the PR's source branch, one agent at a time.
4. **Report.** Each run ends with a fixed-format report I read on my phone at breakfast: result, why it matters, findings with `path:line`, what was verified, open yes/no questions.

## The hard part: safety that does not depend on the model obeying

The prompt says "never push, never SSH". That is not enough, so the runner makes it mechanical:

- **No push possible.** Every git process the agent starts sees `remote.origin.pushurl=/dev/null/no-push`, injected through environment config. Nothing leaves the laptop until I push it myself.
- **No server access.** `ssh`, `scp`, `sftp`, `rsync` and the AWS session manager are shadowed on `PATH` by stubs that exit 1.
- **No shared state.** Each task gets a throwaway worktree on a `night/*` branch; the agent never touches my working checkout.
- **Review tasks are read-only.** The agent must read every changed file of the PR and report coverage as "N of M files read". A low count means the review is not done.

## Result

- Early days: run on a handful of nights so far. Built to run every night; next step is feature tickets, not just reviews.
- Real outputs: full reviews of colleagues' PRs, follow-up passes on my own PRs after reviewer comments, PayVerse edge-case investigations (webhook extra charge, receipt card).
- The same idea runs a second pipeline for freelance mission hunting: nightly fetch, score against my profile, draft cover letters for review.

## Also: my own Claude Code skills

Small skills I wrote for my daily work: one drafts the daily standup from my git and Jira activity, one enforces the team's code style.

## What it shows

I use AI agents the way I'd use a junior teammate: clear task, clear format, limited permissions, and I review everything before it ships.
