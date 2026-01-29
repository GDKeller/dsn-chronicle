---
type: note
status: processed
created: 2026-01-25
spawned:
  - "[[ADR-0001]]"
tags: [docs-system, reso, architecture]
---

# RESO Asset Handling Strategy

> **Note**: This NOTE spawned [[ADR-0001]] on 2026-01-26.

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

## RESO Frontmatter

```yaml
type: resource
subtype: content | link | asset    # Primary subtype (required)
status: inbox | processing | processed
url: https://example.com/source      # Primary source URL
assets:                              # Optional array of local assets
  - assets/filename.pdf
  - assets/screenshot.png
```

### Examples

**Asset RESO** (PDF document):
```yaml
subtype: asset
url: https://example.com/document.pdf
assets:
  - assets/document.pdf
```

**Content RESO** (article with images):
```yaml
subtype: content
url: https://example.com/article
assets:
  - assets/article-diagram.png
  - assets/article-photo.jpg
```

**Link RESO** (API with landing page screenshot):
```yaml
subtype: link
url: https://api.example.com/
assets:
  - assets/api-landing-screenshot.png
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

## Decisions

- ✅ Add `subtype: content | link | asset` to frontmatter (required)
- ✅ Use `assets:` array for multiple files per RESO

## To Be Decided

- Large asset handling (git LFS for files over X MB?)
- Automated content refresh for articles?
