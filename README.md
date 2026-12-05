# Literature Search

A Biorouter extension for public scholarly metadata and citation checks.

Current version: **0.3.0**

Install Literature Search from BAAM in Biorouter, or install the
`literatureagent.brxt` bundle from a verified release.

## Tools

| Task | Tools |
| --- | --- |
| List targets and settings without a network call | `literature_status` |
| Search citation metadata | `literature_openalex_search`, `literature_crossref_search`, `literature_pubmed_search`, `literature_semantic_scholar_search`, `literature_europe_pmc_search` |
| Retrieve individual scholarly records | `literature_openalex_work`, `literature_crossref_work`, `literature_pubmed_summary`, `literature_semantic_scholar_paper`, `literature_arxiv_lookup` |
| Find preprints in a short date range | `literature_preprint_recent` |
| Find research organizations | `literature_ror_search`, `literature_ror_lookup` |
| Read public author metadata by ID | `literature_openalex_author`, `literature_semantic_scholar_author`, `literature_orcid_works` |
| Map identifiers and trace citations | `literature_ncbi_id_convert`, `literature_opencitations_citations`, `literature_openalex_citing`, `literature_openalex_referenced` |
| Check Unpaywall open-access evidence by DOI | `literature_unpaywall_lookup` |

The typed tools replace `literature_get`. The 0.3.0 tools cover the tasks
listed above. Arbitrary provider paths, query parameters and response formats
previously accessible through that tool are outside the typed API. Examples
include raw E-utilities records, unrestricted author or paper lookups, generic
bioRxiv endpoints and manual provider pagination.

## Targets

| Target | Base URL | Metadata |
| --- | --- | --- |
| `openalex` | `https://api.openalex.org` | Works, authors and citations |
| `crossref` | `https://api.crossref.org` | Works and DOI lookup |
| `pubmed` | `https://eutils.ncbi.nlm.nih.gov/entrez/eutils` | Search PMIDs and retrieve summaries |
| `semantic_scholar` | `https://api.semanticscholar.org/graph/v1` | Paper search and paper or author lookup |
| `biorxiv` | `https://api.biorxiv.org` | bioRxiv and medRxiv date ranges |
| `unpaywall` | `https://api.unpaywall.org/v2` | Open-access evidence for a DOI |
| `ror` | `https://api.ror.org/v2` | Organization names and ROR IDs |
| `orcid` | `https://pub.orcid.org/v3.0` | Works for a public ORCID iD |
| `europe_pmc` | `https://www.ebi.ac.uk/EuropePMC/webservices/rest` | Bibliographic search, including preprints |
| `ncbi_id_converter` | `https://pmc.ncbi.nlm.nih.gov/tools/idconv/api/v1` | Map IDs for items in PMC |
| `opencitations` | `https://api.opencitations.net/index/v2` | Citation relationships |
| `arxiv` | `https://export.arxiv.org/api` | Metadata by arXiv identifier |

## Settings and privacy

| Variable | Required | Secret | Purpose |
| --- | --- | --- | --- |
| `LITERATURE_CONTACT_EMAIL` | Unpaywall only | no | Contact email for OpenAlex, Crossref, PubMed, PMC ID Converter and Unpaywall |
| `SEMANTIC_SCHOLAR_API_KEY` | no | yes | Optional header sent only to api.semanticscholar.org |
| `LITERATURE_LOG_LEVEL` | no | no | Server logging, default WARNING |

Use public citations and search terms. The tools send queries or identifiers to
the chosen provider. The kit refuses off-host redirects and applies per-target
request pacing, time limits and response size caps. The tools return selected
metadata and use no local commands or file downloads. Treat returned text as
third-party data, and use stable record IDs in shared notes because raw request
URLs can hold query values.

The legacy PMC OA Web Service retired on 2026-08-25. The PMC ID Converter maps
identifiers. A match there does not establish an open-access license. Supported
PMC OAI license metadata, further ORCID sections, authenticated provider routes,
identity linking and full-text retrieval are outside this release. Unpaywall
search retired on 2026-09-18. DOI lookup remains available. A cross-process
request gate and bundled skill reference files require future kit work.

## Develop and release

Local tests use invented fixtures. The GitHub workflows check the release rules,
start the stdio server, verify the vendored kit and report the built bundle hash.
The candidate uses BRXT adapter kit 1.2.1 and declares no minimum host version.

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

Changes for Biorouter: Replaces the generic request tool with bounded, typed public scholarly metadata lookups tested using invented fixtures.

### Data and services

| Data or service | Kind | Provider | Terms | How it is used | Citation |
| --- | --- | --- | --- | --- | --- |
| [PubMed, through NCBI E-utilities](https://eutils.ncbi.nlm.nih.gov/entrez/eutils) | service | National Center for Biotechnology Information, US National Library of Medicine | NLM does not claim the copyright on the abstracts in PubMed, though journal publishers or authors may, and NCBI places no restrictions on the molecular data it holds, though submitters may claim rights in theirs; scripts are to send E-utilities requests to eutils.ncbi.nlm.nih.gov, make no more than 3 requests a second, pass the tool and email parameters, run any series of more than 100 requests at weekends or between 9 pm and 5 am Eastern Time on weekdays, and make NCBI's disclaimer and copyright notice evident to their users (NCBI policies page, https://www.ncbi.nlm.nih.gov/home/about/policies/, read 2026-11-27) Usage and rights rechecked 2026-12-04 at https://www.ncbi.nlm.nih.gov/books/NBK25497/ and https://www.ncbi.nlm.nih.gov/About/disclaimer.html. | read at run time |  |
| [OpenAlex API](https://openalex.org) | service | OurResearch | OpenAlex releases every record under CC0, in the public domain; a free account's API key gets $1 of API usage a day and calls without a key get $0.10 a day, and the API takes up to 10 requests a second without a key and 30 with a free key (OpenAlex's help pages https://help.openalex.org/access/pricing.md, https://help.openalex.org/access/example-costs.md and https://help.openalex.org/api/authentication.md, read 2026-11-28) Authentication and CC0 terms rechecked 2026-12-04 at https://help.openalex.org/api/authentication/ and https://help.openalex.org/data/licenses/. Anonymous cursor paging beyond the first page requires a key. | read at run time |  |
| [Crossref REST API](https://www.crossref.org) | service | Crossref | No sign-up is needed, almost none of the metadata is subject to copyright and it may be used for any purpose, though some abstracts may be under their publishers' or authors' copyright; the polite pool asks for a mailto address (Crossref REST API page, https://www.crossref.org/documentation/retrieve-metadata/rest-api/, read 2026-11-27) Public limits rechecked 2026-12-04 at https://www.crossref.org/documentation/retrieve-metadata/rest-api/access-and-authentication. Public searches are limited to one request per second and one concurrent request. | read at run time |  |
| [Semantic Scholar Graph API v1](https://www.semanticscholar.org) | service | Allen Institute for AI | The Allen Institute for Artificial Intelligence (AI2) grants a limited, non-exclusive, terminable licence to use the API to reach and display the data Semantic Scholar serves, which stay under the licences that come with them (such as CC BY-NC or ODC-BY) and, for third-party content, its owners' terms; users may not redistribute or sublicense the API or exceed or get around its rate limits, are to credit Semantic Scholar in material that draws on it, and are to cite The Semantic Scholar Open Data Platform in scientific publications whose results used it (Semantic Scholar API License Agreement, last updated May 17, 2023, https://www.semanticscholar.org/product/api/license, read 2026-11-28) Scope rechecked 2026-12-04 at https://api.semanticscholar.org/license/. The default grant covers specified internal noncommercial research or education use. Public displays require provider credit, logo and a source link with utm_source=api. | read at run time | The Semantic Scholar Open Data Platform, the paper the API License Agreement asks scientific publications to cite (https://www.semanticscholar.org/paper/cb92a7f9d9dbcf9145e32fdfa0e70e2a6b828eb1) |
| [bioRxiv and medRxiv API (api.biorxiv.org)](https://api.biorxiv.org) | service | Cold Spring Harbor Laboratory | The API page states no terms of use; the metadata it returns for each preprint includes its license (https://api.biorxiv.org/, read 2026-11-28) Distribution terms rechecked 2026-12-04 at https://www.biorxiv.org/about-biorxiv. Authors retain copyright and select item-specific reuse terms. A numerical API quota is unverified. | read at run time |  |
| [Unpaywall API v2](https://unpaywall.org) | service | OurResearch | Unpaywall runs on the OpenAlex database and gives the same data in its own record format; its REST API looks up one DOI a call, with an email address in the request, and its data feed is for subscribers (OpenAlex's help page https://help.openalex.org/access/unpaywall.md, read 2026-11-28); OpenAlex releases every record of that data under CC0 (https://help.openalex.org/access/pricing.md) API and terms rechecked 2026-12-04 at https://data.unpaywall.org/products/api and https://data.unpaywall.org/legal/terms-of-service. The DOI lookup requires contact email. Search retired on 2026-09-18. | read at run time |  |
| [Research Organization Registry API v2](https://ror.org/registry) | service | Research Organization Registry (Crossref, DataCite and California Digital Library) | ROR IDs and metadata are CC0. The anonymous API currently permits 2,000 requests per five minutes per IP. Official registry and REST API docs read 2026-12-04 at https://ror.org/registry and https://ror.readme.io/docs/rest-api. | read at run time |  |
| [ORCID anonymous public API](https://info.orcid.org/public-client-terms-of-service/) | service | ORCID, Inc. | Public API terms restrict use to noncommercial purposes and prohibit continuous polling. Anonymous section access is documented in general. Live availability of the works section is unverified. Terms and quotas read 2026-12-04 at https://info.orcid.org/public-client-terms-of-service/ and https://info.orcid.org/ufaqs/what-are-the-api-limits/. | read at run time |  |
| [Europe PMC Articles REST API](https://dev.europepmc.org/RestfulWebService) | service | Europe PMC, EMBL European Bioinformatics Institute | The public REST API returns citation records and preprint metadata. Article licenses govern reuse. A numerical REST quota and general metadata license are unverified. API and copyright pages read 2026-12-04 at https://dev.europepmc.org/RestfulWebService and https://dev.europepmc.org/Copyright. | read at run time |  |
| [PMC ID Converter](https://pmc.ncbi.nlm.nih.gov/tools/id-converter-api/) | service | National Center for Biotechnology Information, US National Library of Medicine | The service maps identifiers for articles held in PMC and requests application and developer contact details. The mapping carries no open-access determination. A converter-specific quota is unverified. Documentation and copyright policy read 2026-12-04 at https://pmc.ncbi.nlm.nih.gov/tools/id-converter-api/ and https://pmc.ncbi.nlm.nih.gov/about/copyright/. | read at run time |  |
| [OpenCitations Index API v2](https://api.opencitations.net/index/v2/) | service | OpenCitations | OpenCitations publishes its data under CC0. The API documents 180 requests per minute per IP and encourages a token. Dataset and API pages read 2026-12-04 at https://opencitations.net/ and https://api.opencitations.net/index/v2/. | read at run time |  |
| [arXiv metadata API](https://info.arxiv.org/help/api/user-manual.html) | service | arXiv, Cornell University | API terms allow descriptive metadata reuse. Article redistribution is separately licensed. The legacy API policy asks for one request every three seconds and one connection at a time. API manual and terms read 2026-12-04 at https://info.arxiv.org/help/api/user-manual.html and https://info.arxiv.org/help/api/tou.html. | read at run time |  |

### Contributors

- Wanjun Gu, Baranzini Lab, UCSF: author

The copyright lines and licences of the components above are in `NOTICE`.

Curated and organized by Wanjun Gu, Baranzini Lab, UCSF.

## License

Apache-2.0. See `LICENSE` and `NOTICE`.
