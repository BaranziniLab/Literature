# Literature Search

A Biorouter extension for scholarly literature.

Search and read scholarly metadata from OpenAlex, Crossref, PubMed, Semantic Scholar, bioRxiv and medRxiv, and Unpaywall for citation checks and evidence review. Your Semantic Scholar key goes only to Semantic Scholar. Replaces the former Structured Paper Search extension.

Current version: **0.2.3**

This is a Biorouter extension (a `.brxt` bundle) built on the BRXT adapter kit
1.1.0. Install it from BAAM in Biorouter, or from a file:

```bash
biorouter extension install dist/literatureagent.brxt
```

Releases are published at https://github.com/BaranziniLab/biorouter-literature/releases.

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

## Settings

| Variable | Required | Secret | Purpose |
| --- | --- | --- | --- |
| `LITERATURE_CONTACT_EMAIL` | no | no | Contact email sent to OpenAlex, Crossref, PubMed and Unpaywall, which ask for one (Unpaywall requires it) |
| `SEMANTIC_SCHOLAR_API_KEY` | no | yes | Optional Semantic Scholar API key, sent only to api.semanticscholar.org |
| `LITERATURE_LOG_LEVEL` | no | no | Logging level |

## How it protects your credentials

- Each credential is attached only to requests for its own target's host. A full URL
  that names another host, a path starting with `//`, plain `http` and a redirect to
  another host are all refused, so a prompt that names a URL cannot move a key off
  the service it belongs to.
- Reads use `GET`, or `POST` on the routes declared as reads. Writes go through a
  separate tool that Biorouter asks you to approve every time, and only to declared
  routes.
- The extension never runs a local command. Use Biorouter's Developer shell for that.
- Credential values never appear in tool results, error messages or logs.

## Develop and release

```bash
uv sync
uv run python -m unittest discover -s tests -v   # contract tests and leak suite
uv run python scripts/build_brxt.py               # writes dist/literatureagent.brxt and SHA256SUMS
uv run python scripts/version.py X.Y.Z            # moves every version string together
```

Push a tag `vX.Y.Z` equal to the manifest version to publish a release. The release
workflow refuses any other tag. Do not edit `src/literatureagent/_kit/` or `tests/kit_testing/`:
they are vendored from the kit in the Biorouter repository
(`scripts/brxt-adapter-kit/`, documented in `docs/extensions/brxt-adapter-kit.md`).

## Provenance and credits

<!-- Generated from provenance.json by the Biorouter BRXT adapter kit. Do not edit by hand: scripts/build_brxt.py refuses a section that differs (PV17). -->

Made by the Baranzini Lab (Wanjun Gu, UCSF).

Original work of the Baranzini Lab.

### Sources

| Source | Version or commit | Licence | Credit and people | Use and what |
| --- | --- | --- | --- | --- |
| [FastMCP](https://github.com/PrefectHQ/fastmcp) | version 4.2.3 | Apache-2.0 | Prefect | installed as a dependency: Python dependency: the MCP server framework the adapter runs on |
| [HTTPX](https://github.com/encode/httpx) | version 0.28.1 | BSD-3-Clause | Encode OSS Ltd | installed as a dependency: Python dependency: the HTTP client the kit's safe_http sends every request with |
| [Pydantic](https://github.com/pydantic/pydantic) | version 2.13.4 | MIT | Pydantic Services Inc. and individual contributors | installed as a dependency: Python dependency: the schemas of the tools' arguments |
| [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk) | version 2.3.0 | MIT | Anthropic, PBC | installed as a dependency: Python dependency: the MCP types (mcp.types) the kit's tools return and annotate; FastMCP installs it |

### Data and services

| Data or service | Kind | Provider | Terms | How it is used | Citation |
| --- | --- | --- | --- | --- | --- |
| [PubMed, through NCBI E-utilities](https://eutils.ncbi.nlm.nih.gov/entrez/eutils) | service | National Center for Biotechnology Information, US National Library of Medicine | NLM does not claim the copyright on the abstracts in PubMed, though journal publishers or authors may, and NCBI places no restrictions on the molecular data it holds, though submitters may claim rights in theirs; scripts are to send E-utilities requests to eutils.ncbi.nlm.nih.gov, make no more than 3 requests a second, pass the tool and email parameters, run any series of more than 100 requests at weekends or between 9 pm and 5 am Eastern Time on weekdays, and make NCBI's disclaimer and copyright notice evident to their users (NCBI policies page, https://www.ncbi.nlm.nih.gov/home/about/policies/, read 2026-11-27) | read at run time |  |
| [OpenAlex API](https://openalex.org) | service | OurResearch | OpenAlex releases every record under CC0, in the public domain; a free account's API key gets $1 of API usage a day and calls without a key get $0.10 a day, and the API takes up to 10 requests a second without a key and 30 with a free key (OpenAlex's help pages https://help.openalex.org/access/pricing.md, https://help.openalex.org/access/example-costs.md and https://help.openalex.org/api/authentication.md, read 2026-11-28) | read at run time |  |
| [Crossref REST API](https://www.crossref.org) | service | Crossref | No sign-up is needed, almost none of the metadata is subject to copyright and it may be used for any purpose, though some abstracts may be under their publishers' or authors' copyright; the polite pool asks for a mailto address (Crossref REST API page, https://www.crossref.org/documentation/retrieve-metadata/rest-api/, read 2026-11-27) | read at run time |  |
| [Semantic Scholar Graph API v1](https://www.semanticscholar.org) | service | Allen Institute for AI | The Allen Institute for Artificial Intelligence (AI2) grants a limited, non-exclusive, terminable licence to use the API to reach and display the data Semantic Scholar serves, which stay under the licences that come with them (such as CC BY-NC or ODC-BY) and, for third-party content, its owners' terms; users may not redistribute or sublicense the API or exceed or get around its rate limits, are to credit Semantic Scholar in material that draws on it, and are to cite The Semantic Scholar Open Data Platform in scientific publications whose results used it (Semantic Scholar API License Agreement, last updated May 17, 2023, https://www.semanticscholar.org/product/api/license, read 2026-11-28) | read at run time | The Semantic Scholar Open Data Platform, the paper the API License Agreement asks scientific publications to cite (https://www.semanticscholar.org/paper/cb92a7f9d9dbcf9145e32fdfa0e70e2a6b828eb1) |
| [bioRxiv and medRxiv API (api.biorxiv.org)](https://api.biorxiv.org) | service | Cold Spring Harbor Laboratory | The API page states no terms of use; the metadata it returns for each preprint includes its license (https://api.biorxiv.org/, read 2026-11-28) | read at run time |  |
| [Unpaywall API v2](https://unpaywall.org) | service | OurResearch | Unpaywall runs on the OpenAlex database and gives the same data in its own record format; its REST API looks up one DOI a call, with an email address in the request, and its data feed is for subscribers (OpenAlex's help page https://help.openalex.org/access/unpaywall.md, read 2026-11-28); OpenAlex releases every record of that data under CC0 (https://help.openalex.org/access/pricing.md) | read at run time |  |

### Contributors

- Wanjun Gu, Baranzini Lab, UCSF: author

The copyright lines and licences of the components above are in `NOTICE`.

Curated and organized by Wanjun Gu, Baranzini Lab, UCSF.

## License

Apache-2.0. See `LICENSE` and `NOTICE`.
