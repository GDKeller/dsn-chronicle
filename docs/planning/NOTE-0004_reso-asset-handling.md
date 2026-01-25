---
type: note
created: 2026-01-25
tags: [docs-system, reso, architecture]
---

# RESO Asset Handling Strategy

## RESO Subtypes by Primary URL Target

| Type | URL Points To | Handling |
|------|---------------|----------|
| **Content** | Article, blog post, text | Ingest content as markdown in RESO body |
| **Link** | Site, API, documentation, tools | Remote pointer - primary resource stays external |
| **Asset** | File (PDF, JPG, etc.) | Download to `docs/resources/assets/` |

**Note:** Subtypes are not mutually exclusive. Any RESO can have associated assets:
- **content + assets** → article with embedded images downloaded locally
- **link + assets** → API docs with a screenshot of the landing page

## Directory Structure

```
docs/resources/
├── assets/                    # Downloaded file assets
│   ├── some-diagram.jpg
│   └── some-document.pdf
├── RESO-0001_example.md       # RESO records
└── ...
```

## RESO Metadata for Assets

When a RESO has a downloaded asset, add frontmatter:

```yaml
url: https://example.com/original-source.pdf   # Original source
asset: assets/filename.pdf                      # Local path (relative to resources/)
```

## Existing PDFs

The existing PDFs in `docs/resources/` root should eventually be moved to `assets/`:
- `DSNMissionContactList_2026-January.pdf`
- `DSN_Current_Mission_Set_7-2020.pdf`

## Content Ingestion

For content-type RESOs (articles), the markdown body should contain:
- Ingested/converted content
- Source attribution
- Date accessed

## To Be Decided

- Should we add `reso_type: content | link | asset` to frontmatter?
- Large asset handling (git LFS for files over X MB?)
- Automated content refresh for articles?
- Multiple assets per RESO: use `assets:` array instead of singular `asset:`?
