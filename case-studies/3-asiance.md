---
summary: A Salesforce plugin and an AWS pipeline that sends KakaoTalk campaigns for luxury brands at 10,000 req/s.
title: A KakaoTalk messaging SaaS for Louis Vuitton, Celine and TAG Heuer, built from scratch to 10,000 req/s
tag: Serverless · Full-stack · 2022–2025
stack: AWS SAM, API Gateway, Lambda, DynamoDB, SQS, S3, Glue, Athena, Cognito, Okta, React, TypeScript
---

## Context

At Asiance Korea I built a SaaS product from an empty repository to a platform used by luxury brands: Louis Vuitton, Celine, TAG Heuer. I worked directly with the CTO of LVMH Asia and the GM of Puig.

## Problem

Luxury brands run their customer relationships in Salesforce, but their Korean customers live on KakaoTalk. The product closed that gap: a Salesforce plugin sends a filtered customer list to our AWS platform, which delivers the KakaoTalk messages. One campaign means thousands of messages at once, so the backend had to absorb sudden bursts without dropping or duplicating any.

## What I did

- **Serverless backend that scales on its own.** API Gateway + Lambda + DynamoDB, with SQS absorbing peaks, all in SAM templates. Scaled to 10,000 requests per second with 99%+ availability.
- **Salesforce plugin → AWS pipeline.** The plugin pushes the filtered customer list; the platform queues it and sends at up to 10,000 requests per second.
- **Brand dashboard.** React/TypeScript: delivery stats for every campaign, and a template designer for the messages.
- **Data lake.** S3 + Glue + Athena so analytics queries never hit the production tables.
- **Enterprise SSO.** Okta and Cognito, so brand employees log in with their company accounts.

## Result

- 10,000 req/s, 99%+ availability, sold to three luxury brands.

## What it shows

I can design for scale before it arrives, keep cost proportional to traffic, and sit in a room with enterprise clients.
