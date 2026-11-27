---
summary: 15–20 password-in-URL HTTP crons turned into tested, locked CLI commands, without stopping the business.
title: Making a 10-year-old PHP codebase safe to change
tag: Legacy modernisation · Backend · 2026
stack: PHP, CodeIgniter, Eloquent, PHPUnit, MySQL, Bitbucket Pipelines, logrotate, flock
---

## Problem

Shuttle's background jobs (invoicing, refunds, order notifications, VIP program, birthday bonuses, discount pushes) ran as HTTP endpoints called by cron with a password in the URL. No tests, no locking, logs that grew until someone truncated them. A job that ran twice could send two pushes or grant two bonuses. Nobody wanted to touch them.

## What I did

- **Endpoints → CLI commands.** Moved the crons, one at a time, to CLI commands on a service/repository architecture (Eloquent models instead of raw V1 database calls), each with PHPUnit tests for the success and failure paths. Then removed the old endpoints, their passwords and crontab lines.
- **No overlapping runs.** `flock` around jobs that must never run twice at once; a job that needs a lock now waits briefly instead of silently skipping its tick.
- **Business values out of code.** VIP thresholds, bonus amounts and push thresholds moved from enums and constants into config, so a business change is not a code change.
- **Logs.** Replaced truncation jobs with logrotate, owned by the infrastructure repo.
- **Deploy pipeline.** The TEST server is stopped every night to save cost, and deploys at that time failed. The pipeline now starts TEST first, waits until it accepts SSH (bounded by real time, retried status checks), then deploys.
- **2FA for the driver/order tracking app (Kiwi).** MFA services, trusted devices and an MFA gate on token issuance, with unit and integration tests.
- **Delivery areas.** Refactored the delivery area admin API to repositories, DTOs and explicit routes, then moved its React UI to the new design system.

## Result

- 15–20 HTTP crons turned into tested CLI commands.
- ~660 commits in 2026 on this codebase, most of them small, tested, reviewed steps instead of big rewrites.

## Earlier: same work at DGAC (French civil aviation)

Two and a half years as a freelancer (Oct 2018 – May 2021). Led the migration from vanilla JS to Vue.js, trained the team on it, built the CI pipelines, wrote PHP performance algorithms.

## What it shows

I can walk into a codebase older than most of the team and make it better every week without stopping the business.
