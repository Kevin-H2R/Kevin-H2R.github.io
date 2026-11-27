---
summary: FirstData to PayVerse on a live food-delivery platform: 3DS, saved cards, refunds, and a database that refuses double charges.
title: Replacing the payment gateway of a 10-year-old delivery platform without charging anyone twice
tag: Payments · Backend · 2026
stack: PHP (CodeIgniter + Eloquent service layer), MySQL, PHPUnit, Bruno, OpenAPI, cron/CLI commands
---

## Problem

Shuttle is a food-delivery platform in Korea: customer website, mobile apps, vendor and admin tools, one PHP codebase started in 2015 with 24,000+ commits. Card payments ran on FirstData. The business moved to PayVerse, a Korean gateway. Every way of paying had to move: new card through the hosted form, 3DS, saved cards, digital wallets, payment requests sent to customers, refunds.

## Constraints

- **Money moves in two systems that disagree.** The browser, the webhook and our database each learn about a payment at different times. Customers close tabs mid-3DS, double-tap "pay", lose network on the phone.
- **Old cards keep working.** Customers had saved FirstData cards. Switching them all off on one day was not acceptable.
- **No downtime, no rewrite.** Live platform, real orders every minute, legacy code around every payment path.
- **Strict crypto.** SHA-512 request signing, AES-128-CBC card field encryption, billkeys (card tokens) instead of card numbers.

## What I did

I led the integration end to end: ~100 commits on the main ticket plus sub-tickets, from the first offline proof of concept (crypto self-check script, two flows) to production.

- **One state machine per payment attempt.** Every attempt is a `payverse_transaction` row with explicit states: INITIATED, PROCESSING, SUCCESS, FAILED, DECLINE, SUPERSEDED, EXPIRED, ORPHANED, REFUNDED. Every entry point (start payment, browser return, webhook, order creation, crons) is written as "given the latest row, what is allowed now".
- **Never charge twice.** Before calling PayVerse, the cart row is locked (`SELECT … FOR UPDATE`) so two taps serialise. One transaction per order and per payment request, enforced in the database. If money was already taken but the order was never created (crash, closed tab), the next attempt reuses that payment instead of charging again.
- **Abandoned and late payments.** A window abandoned mid-3DS is superseded, not left locking the cart. If PayVerse still approves the old one later, the webhook marks it ORPHANED and a CLI command refunds it automatically. Before expiring a session, the backend asks PayVerse for its real status instead of guessing.
- **Settle window.** After the browser returns, the backend polls PayVerse every 5 s for up to 30 s so the customer sees a real result, not "pending". If PayVerse is unreachable the API answers 503 instead of pretending the payment is pending.
- **Audit trail.** An append-only event table records every exchange with PayVerse, with secrets redacted, so support can answer "what happened to this payment" without reading logs.
- **Migration window.** A site setting sets a FirstData cutoff date. Until then, old cards are listed next to PayVerse cards and still work. After it, they are refused cleanly.

## The hard part

Not the API calls. The cases in between: a webhook arriving before the browser returns, a coupon changing the amount mid-session, an app restart in the middle of 3DS, a second tap 200 ms after the first. I wrote them down first as sequence diagrams (one per flow, every branch numbered), reviewed them with the team, then implemented each branch with a test, including a race-condition test on concurrent payment requests.

## Result

- Production merchant IDs tested end to end on 2026-11-26; release in progress. <!-- update when live -->
- Every flow documented: Mermaid sequence diagrams, OpenAPI descriptions, Bruno request collections the team uses to reproduce each path.

## What it shows

Payments are a distributed-systems problem dressed up as an API integration. I design for the failure cases first, make the database enforce what must never happen, and leave documentation the next engineer can follow.
