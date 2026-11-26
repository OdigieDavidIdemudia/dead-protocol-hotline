---
inclusion: always
---

# Dead Protocol Hotline — product steering

## What this is

A bridge that lets a modern interface talk to a dead protocol before the last client disappears.
The MVP revives **Gopher (RFC 1436)** as a read-only hotline with an *explainable history* of every
exchange.

## Who it is for

- Curators and archivists who need to document a protocol before its clients vanish.
- Developers who have heard of Gopher and want to see the wire, not a blog post about it.
- Judges watching a three-minute demo.

## The one sentence

> You dial a dead server, and the hotline explains every byte the server said back.

## Non-goals

- Not a general Gopher browser. One read-only flow: connect, request, receive, explain.
- Not a proxy. No live third-party traffic. Every exchange is replayed from a fixture.
- No accounts, billing, admin roles or multi-tenancy. One seeded demo user.
- No React build step, no npm, no paid service.

## Voice

Dry, precise, a little haunted. It is a Halloween build: the interface may be playful, the protocol
explanation never is. Never imply a fixture is a live capture — say "recorded" or "authored fixture"
and mean it.

## Demo bar

A first-time visitor must understand the problem, run a session and read the annotated transcript in
under three minutes, with no instructions from us.
