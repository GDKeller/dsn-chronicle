---
type: adr
status: active
context_date: 2026-01-25
created: 2026-01-26
tags: [docs-system, reso, architecture]
---

# ADR-0001: RESO Asset Handling Strategy

## Context

Resources (RESOs) can reference different types of external content: articles, APIs, documentation, and downloadable files like PDFs. We needed a consistent way to handle and store these different types.

## Considered Approaches

### Approach 1: Single `url` field, no local storage
- All resources remain external
- Pros: Simple, no storage concerns
- Cons: External links can break, PDFs not searchable locally

### Approach 2: Download everything locally
- All content stored in repo
- Pros: Fully offline, version controlled
- Cons: Bloats repo, licensing concerns for some content

### Approach 3: Subtype-based handling (selected)
- Categorize RESOs by primary URL target type
- Download assets selectively to `docs/resources/assets/`
- Keep links as remote pointers

## Decision

Use subtype-based handling with three categories:

| Subtype | URL Points To | Handling |
|---------|---------------|----------|
| `content` | Article, blog post, text | Ingest content as markdown in RESO body |
| `link` | Site, API, documentation | Remote pointer - stays external |
| `asset` | File (PDF, JPG, etc.) | Download to `docs/resources/assets/` |

Subtypes are not mutually exclusive. Any RESO can have associated assets via `assets:` array.

## RESO Frontmatter

```yaml
type: resource
subtype: content | link | asset    # Primary subtype (required)
status: inbox | processing | processed
url: https://example.com/source    # Primary source URL
assets:                            # Optional array of local assets
  - assets/filename.pdf
  - assets/screenshot.png
```

## Directory Structure

```
docs/resources/
├── assets/                    # Downloaded file assets
│   ├── some-diagram.jpg
│   └── some-document.pdf
├── RESO-0001_example.md       # RESO records
└── ...
```

## Consequences

- More metadata to maintain (`subtype`, `assets`)
- Clear separation between links and downloaded content
- PDFs and important files preserved locally
- Repo size manageable (only assets explicitly downloaded)

## Open Questions

- Large asset handling (git LFS for files over X MB?) - to be decided later
- Automated content refresh for articles? - not implemented

## Spawned Items

- No immediate tasks spawned
- Existing PDFs in `docs/resources/` should be moved to `assets/` (low priority cleanup)
