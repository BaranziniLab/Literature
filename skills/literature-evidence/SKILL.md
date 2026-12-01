---
name: literature-evidence
description: "How to call LiteratureAgent's tools to search scholarly sources and verify citations."
---

# Calling Literature Search

This skill says how to call the Literature Search extension's tools. For the method itself, use the BAAM skill `scientific-research`.

## Tools

- `literature_status`: shows which targets are configured, their routes and which settings are present. It never shows a value and makes no network call.
- `literature_get`: reads from a target. It sends `GET`, or `POST` on routes declared as reads, and is marked read only, so Biorouter's Smart approval runs it without asking.

## Targets

| Target | Base URL | Credential | Reads | Writes |
| --- | --- | --- | --- | --- |
| `openalex` | `https://api.openalex.org` | none | GET `/**` | none |
| `crossref` | `https://api.crossref.org` | none | GET `/**` | none |
| `pubmed` | `https://eutils.ncbi.nlm.nih.gov/entrez/eutils` | none | GET `/*.fcgi` | none |
| `semantic_scholar` | `https://api.semanticscholar.org/graph/v1` | `SEMANTIC_SCHOLAR_API_KEY` (header, optional) | GET `/**` | none |
| `biorxiv` | `https://api.biorxiv.org` | none | GET `/**` | none |
| `unpaywall` | `https://api.unpaywall.org/v2` | none | GET `/**` | none |

## Rules

- Call `literature_status` first. It shows which targets are configured and which
  settings are missing, without showing any value.
- Pass `path` relative to the target's base URL, for example `/works`. Put
  query values in `query`, not in the path.
- A full URL is accepted only on the target's own host. The extension refuses any
  other host, so do not try to reach other services through it.
- Never put a credential in a tool argument. The extension attaches it.
- This extension is read only: it has no write tool.
