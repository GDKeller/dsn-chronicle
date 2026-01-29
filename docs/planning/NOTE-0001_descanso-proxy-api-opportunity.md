---
type: note
status: inbox
created: 2026-01-24
tags: [idea, api, descanso, accessibility, ai]
---

# Proxy API for DESCANSO/NASA Research Materials

## The Problem

There's a wealth of research, knowledge, and PDFs on sites like DESCANSO (and NASA broadly) that are:
- Not accessible via any API
- Not queryable or searchable in a structured way
- Locked in PDF format
- Difficult for both humans and AI agents to discover and consume

## The Opportunity

Create a "proxy API" to surface this knowledge to the public - for humans and AI agents alike.

## Rough Ideas

- Crawl/index DESCANSO and similar NASA technical resource sites
- Extract and structure content from PDFs
- Provide search/query endpoints
- Expose as REST API or MCP server
- Could enable:
  - Natural language queries about DSN capabilities
  - AI agents that can answer deep technical questions
  - Better discoverability of obscure but valuable documentation
  - Layman-friendly summaries generated from technical sources

## Questions to Explore

- Licensing/terms of use for NASA materials (generally public domain?)
- Scope: just DESCANSO or broader NASA technical docs?
- Storage/hosting requirements for indexed content
- How to handle PDF extraction quality issues
- Keep updated as new materials are published?

## Related

- RESO-0003 through RESO-0006 (DESCANSO resources)
