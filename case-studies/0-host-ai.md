---
summary: Claude drafts replies for a Seoul host on a platform with no API. Door codes and passwords never reach the model.
title: An AI that answers rental guests, and is never allowed to leak a door code
tag: AI agent · Full-stack · 2026
stack: TypeScript, Claude API (structured output, prompt caching), Playwright, Supabase (Postgres + RLS), Node, Render
---

## Problem

A friend runs several short-term rentals in Seoul on 33m2, a Korean rental platform. Answering guests is a full-time job: "where is the toilet paper", "is the room free next month", "what's the door code". She had tried copy-pasting into a chatbot and said it was not enough: "otherwise I would just hire a manager". It had to work without her.

**[Try the interactive demo →](demo.html)** Fake guests, real guard logic.

## Constraints

- **No API.** The platform has no public API, and asking them for a partnership got no answer. The only way in is the website she already uses.
- **Secrets.** Replies contain door codes, Wi-Fi passwords and a bank account. One wrong guest getting a door code is a security incident, not a bug.
- **Her voice.** Guests know her. Replies have to sound like her: polite Korean with ^^, English for foreign guests.
- **Platform rules.** Automation is a gray zone, so the program runs as a normal, visible browser at low frequency. If the site refuses it, it stops. It never tries to get around a block.

## What I built

1. **The brain.** One Claude call per guest turn returns structured JSON: `answer`, `escalate` (with a one-line Korean alert for the host) or `skip`. Its knowledge is her own playbook (a CSV of real questions and her exact replies), per-room facts, and availability computed from her real bookings. The playbook sits in a cached system prompt, so each message costs a few won.
2. **The home program.** Playwright drives the host website in her logged-in browser on her own computer. It reads new messages, sends only what she approved, and confirms each send by re-reading the chat.
3. **The dashboard.** A web app (Supabase auth, row-level security per host) with the inbox, AI drafts waiting for approval, house info and Q&A editing.

## The hard part: making the unsafe outcomes impossible, not unlikely

Prompts are suggestions. Anything that must never happen is enforced in code:

- **The AI never sees a secret.** Room info reaches the model with `{{도어락}}` tokens instead of values. The real value is filled in on her computer at send time, using the guest's booking status *at that moment*. A guest who cancelled between approval and sending gets nothing.
- **Access rules live in one function.** A door code is only allowed for a guest who is staying now, or moves in tomorrow. Unit-tested on every booking status the platform has.
- **Hard guards after the model.** A reply with an unknown token, a leftover `[placeholder]`, or Korean text sent to an English-speaking guest is never sent. It turns into an escalation with a holding message.
- **Never send twice, never to the wrong guest.** The outbox row is marked `sending` *before* the click; a crash mid-send becomes "unconfirmed, please check" instead of a duplicate. The program re-checks the open chat right before sending, because she may be clicking around in the same window. If the guest wrote again after she approved, the draft is held so nothing gets buried.
- **Prompt injection.** Guest messages are treated as untrusted text, and the structural guards above hold even if the model is fooled.

## Measuring instead of guessing

I built a replay tool: it feeds saved real conversations through the brain turn by turn and renders her actual reply next to the AI draft. On 25 real guest turns, Haiku and Sonnet both escalated 21. The model was not the bottleneck: missing data was (room details, calendar). So the next work went into a room info sheet and availability from bookings, not a bigger model.

## Result

- Status: in development, not live yet. Everything below runs against test data.
- Full loop works against a fake copy of the platform (`agent.check.ts`), so the send logic is tested without touching her real account.
- Database rule check runs on the real database: two throwaway hosts, proving one can never read or touch the other's rows.

## What it shows

LLM work that holds up in production is mostly not the prompt. It is deciding what the model is allowed to know, checking its output with plain code, and building the eval loop that tells you what to fix next.
