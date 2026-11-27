---
summary: One card flow (3DS, rebills, vault) behaving the same on Stripe, Airwallex, Finix and NMI.
title: Card payments across four providers for a payment orchestration platform
tag: Payments · Freelance · 2025–2026
stack: Node.js, TypeScript, Next.js, PostgreSQL, Drizzle, Inngest, Vercel, Stripe, Airwallex, Finix, NMI, Basis Theory
---

## Context

Six-month freelance mission (remote from Seoul) for Tagada, a French company building a payment orchestration platform: one API in front of several payment providers (Stripe, Airwallex, Finix, NMI), so merchants can route, retry and rebill across them.

## Problem

Every provider handles 3DS, saved cards and recurring charges differently. Merchants need one behaviour on top of all of them, and card data that is not locked into any single provider.

## What I did

- **White-label card tokenization proxy** on Basis Theory, so card data never touches the merchant's servers and the vault is not tied to one provider.
- **Card payment flows** across providers: 3DS, merchant-initiated transactions (MIT), rebill, vault tokenization, idempotency.
- **Card-brand blocking** for merchants who must refuse some networks.

## Result

- One card flow (3DS, MIT, rebill, vault) with the same behaviour on Stripe, Airwallex, Finix and NMI.
- Card data held in a provider-independent vault, not locked into any one provider.

## What it shows

Recurring billing fails quietly. I find where the money leaks and close it, across several providers at once.
