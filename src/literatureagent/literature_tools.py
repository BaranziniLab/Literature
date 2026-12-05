"""Read-only MCP tools over fixed scholarly metadata routes."""

import re
from typing import Annotated, Literal
from urllib.parse import quote, urlsplit

from pydantic import Field

from literatureagent import metadata as md
from literatureagent._kit import tools
from literatureagent._kit.safe_http import NotConfigured, RequestRefused

Query = Annotated[str, Field(min_length=1, max_length=500)]
Name = Annotated[str, Field(min_length=1, max_length=200)]
Limit = Annotated[int, Field(ge=1, le=md.MAX_ITEMS)]
Doi = Annotated[str, Field(min_length=7, max_length=200, description="Bare DOI, without https://doi.org/.")]
ARXIV_ID = r"(?:[0-9]{4}\.[0-9]{4,5}|[a-z-]+(?:\.[A-Z]{2})?/[0-9]{7})(?:v[1-9][0-9]*)?"
OPENALEX_FIELDS = "id,display_name,doi,publication_year,type,cited_by_count"
SEMANTIC_FIELDS = "paperId,title,authors,externalIds,year,venue,isOpenAccess"
NCBI_TOOL = "literatureagent"


def matched(value, pattern, name):
    if not re.fullmatch(pattern, value, flags=re.ASCII):
        raise RequestRefused(f"Enter a valid {name} identifier.")
    return value


def doi_path(value):
    matched(value, r"10\.[0-9]{4,9}/[A-Za-z0-9._;()/+:-]+", "DOI")
    if any(not segment or segment.split(";", 1)[0] in {".", ".."} for segment in value.split("/")):
        raise RequestRefused("Enter a valid DOI identifier.")
    return quote(value, safe="/")


def is_https_location(value):
    if not isinstance(value, str) or not value.startswith("https://") or re.search(r"[\x00-\x20\x7f\\]", value):
        return False
    try:
        url = urlsplit(value)
        return bool(url.hostname) and url.username is None and url.port in (None, 443)
    except ValueError:
        return False


def register_literature_tools(mcp, spec, http):
    def register(fn, description):
        tools.typed_tool(mcp, spec, fn, name=f"literature_{fn.__name__}", description=description, writes=False)

    def get(service, path, query=None, *, accept=None):
        return md.response_body(http, service, path, query, accept)

    def openalex_page(query, limit):
        payload = md.obj(get("openalex", "/works", {**query, "per_page": limit, "select": OPENALEX_FIELDS}))
        return md.collected("openalex", md.rows(payload.get("results"), "openalex"),
                            md.openalex_work, limit=limit, total=md.obj(payload.get("meta")).get("count"))

    def openalex_search(query: Query, limit: Limit = 10):
        return tools.run_request(http, lambda: openalex_page({"search": query}, limit))

    def openalex_work(work_id: Annotated[str, Field(pattern=r"^W[0-9]{1,15}$")]):
        return tools.run_request(http, lambda: md.singleton(
            "openalex", get("openalex", f"/works/{work_id}", {"select": OPENALEX_FIELDS}), md.openalex_work))

    def crossref_search(query: Query, limit: Limit = 10):
        def request():
            selected = "DOI,title,author,container-title,published,type"
            body = get("crossref", "/works", {"query.bibliographic": query, "rows": limit, "select": selected})
            payload = md.obj(md.obj(body).get("message"))
            return md.collected("crossref", md.rows(payload.get("items"), "crossref"),
                                md.crossref_work, limit=limit, total=payload.get("total-results"))
        return tools.run_request(http, request)

    def crossref_work(doi: Doi):
        def request():
            body = get("crossref", f"/works/{doi_path(doi)}")
            return md.singleton("crossref", md.obj(body).get("message"), md.crossref_work)
        return tools.run_request(http, request)

    def pubmed_search(query: Query, limit: Limit = 10):
        def request():
            body = get("pubmed", "/esearch.fcgi", {"db": "pubmed", "term": query, "retmax": limit,
                                                  "retmode": "json", "tool": NCBI_TOOL})
            payload = md.obj(md.obj(body).get("esearchresult"))
            found = md.rows(payload.get("idlist"), "pubmed")
            return md.collected("pubmed", [{"id": v} for v in found], lambda row: md.item("pubmed", row["id"]),
                                limit=limit, total=md.record_count(payload.get("count")))
        return tools.run_request(http, request)

    def pubmed_summary(pmid: Annotated[str, Field(pattern=r"^[1-9][0-9]{0,11}$")]):
        def request():
            body = get("pubmed", "/esummary.fcgi", {"db": "pubmed", "id": pmid, "retmode": "json", "tool": NCBI_TOOL})
            return md.singleton("pubmed", md.obj(md.obj(body).get("result")).get(pmid), md.pubmed_summary)
        return tools.run_request(http, request)

    def semantic_scholar_search(query: Query, limit: Limit = 10):
        def request():
            payload = md.obj(get("semantic_scholar", "/paper/search",
                                 {"query": query, "limit": limit, "fields": SEMANTIC_FIELDS}))
            return md.collected("semantic_scholar", md.rows(payload.get("data"), "semantic_scholar"),
                                md.semantic_paper, limit=limit, total=payload.get("total"))
        return tools.run_request(http, request)

    def semantic_scholar_paper(paper_id: Annotated[str, Field(pattern=r"^[0-9a-fA-F]{40}$")]):
        return tools.run_request(http, lambda: md.singleton(
            "semantic_scholar", get("semantic_scholar", f"/paper/{paper_id}", {"fields": SEMANTIC_FIELDS}),
            md.semantic_paper))

    def preprint_recent(server: Literal["biorxiv", "medrxiv"], start_date: str, end_date: str):
        def request():
            start, end = md.iso_date(start_date), md.iso_date(end_date)
            if not 0 <= (end - start).days <= 7:
                raise RequestRefused("Choose an ordered date range spanning at most seven days.")
            body = md.obj(get("biorxiv", f"/details/{server}/{start}/{end}/0"))
            records = md.rows(body.get("collection"), "biorxiv")
            messages = md.array(body.get("messages"))
            page = md.obj(messages[0]) if messages else {}
            total = md.record_count(page.get("total"))
            if total is None:
                raise RequestRefused("biorxiv: the provider did not report the total record count.")
            return md.collected("biorxiv", records, md.preprint, total=total)
        return tools.run_request(http, request)

    def unpaywall_lookup(doi: Doi):
        def request():
            path = doi_path(doi)
            if not http.env().get("LITERATURE_CONTACT_EMAIL", "").strip():
                raise NotConfigured("Set LITERATURE_CONTACT_EMAIL in the extension's settings for Unpaywall.")
            body = md.obj(get("unpaywall", f"/{path}"))
            returned = md.text(body.get("doi"))
            is_oa = body.get("is_oa")
            if returned is None or returned.casefold() != doi.casefold() or type(is_oa) is not bool:
                raise RequestRefused("unpaywall: the response did not verify open-access metadata for that DOI.")
            location = md.obj(body.get("best_oa_location"))
            if is_oa and not any(is_https_location(location.get(field)) for field in ("url", "url_for_landing_page", "url_for_pdf")):
                raise RequestRefused("unpaywall: the provider reported open access without a verified location.")
            return md.singleton("unpaywall", body, md.unpaywall)
        return tools.run_request(http, request)

    def ror_search(name: Name, limit: Limit = 10):
        def request():
            body = md.obj(get("ror", "/organizations", {"query": name}))
            return md.collected("ror", md.rows(body.get("items"), "ror"), md.ror,
                                limit=limit, total=body.get("number_of_results"))
        return tools.run_request(http, request)

    def ror_lookup(ror_id: Annotated[str, Field(pattern=r"^0[0-9a-hj-km-np-tv-z]{6}[0-9]{2}$")]):
        return tools.run_request(http, lambda: md.singleton(
            "ror", get("ror", f"/organizations/{ror_id}"), md.ror))

    def openalex_author(author_id: Annotated[str, Field(pattern=r"^A[0-9]{1,15}$")]):
        return tools.run_request(http, lambda: md.singleton(
            "openalex", get("openalex", f"/authors/{author_id}",
                            {"select": "id,display_name,works_count,cited_by_count"}), md.openalex_author))

    def semantic_scholar_author(author_id: Annotated[str, Field(pattern=r"^[0-9]{1,15}$")]):
        return tools.run_request(http, lambda: md.singleton(
            "semantic_scholar", get("semantic_scholar", f"/author/{author_id}",
                                     {"fields": "authorId,name,paperCount,citationCount"}), md.semantic_author))

    def orcid_works(orcid_id: Annotated[str, Field(pattern=r"^[0-9]{4}-[0-9]{4}-[0-9]{4}-[0-9]{3}[0-9X]$")]):
        def request():
            body = md.obj(get("orcid", f"/{orcid_id}/works", accept="application/vnd.orcid+json"))
            return md.collected("orcid", md.rows(body.get("group"), "orcid"), md.orcid_work)
        return tools.run_request(http, request)

    def europe_pmc_search(query: Query, preprints_only: bool = False, limit: Limit = 10):
        def request():
            terms = f"({query}) AND SRC:PPR" if preprints_only else query
            body = md.obj(get("europe_pmc", "/search",
                              {"query": terms, "format": "json", "resultType": "lite", "pageSize": limit}))
            records = md.rows(md.obj(body.get("resultList")).get("result"), "europe_pmc")
            if preprints_only:
                records = [record for record in records if md.obj(record).get("source") == "PPR"]
            return md.collected("europe_pmc", records,
                                md.europe_pmc, limit=limit, total=body.get("hitCount"))
        return tools.run_request(http, request)

    def ncbi_id_convert(identifier: Annotated[str, Field(max_length=200)], id_type: Literal["pmid", "pmcid", "doi"]):
        def request():
            if id_type == "doi":
                doi_path(identifier)
            else:
                matched(identifier, r"[1-9][0-9]{0,11}" if id_type == "pmid" else r"PMC[1-9][0-9]{0,11}", id_type)
            body = md.obj(get("ncbi_id_converter", "/articles/", {"ids": identifier, "idtype": id_type, "format": "json",
                                                               "tool": NCBI_TOOL}))
            return md.collected("ncbi_id_converter", md.rows(body.get("records"), "ncbi_id_converter"), md.ncbi_id)
        return tools.run_request(http, request)

    def opencitations_citations(doi: Doi, direction: Literal["incoming", "outgoing"] = "incoming", limit: Limit = 10):
        def request():
            route = "citations" if direction == "incoming" else "references"
            data = get("opencitations", f"/{route}/doi:{doi_path(doi)}", accept="application/json")
            return md.collected("opencitations", md.rows(data, "opencitations"), md.citation, limit=limit)
        return tools.run_request(http, request)

    def arxiv_lookup(arxiv_id: Annotated[str, Field(max_length=50)]):
        def request():
            identifier = matched(arxiv_id, ARXIV_ID, "arXiv")
            return md.atom_entries(get("arxiv", "/query", {"id_list": identifier, "max_results": 1},
                                       accept="application/atom+xml"))
        return tools.run_request(http, request)

    def openalex_citing(work_id: Annotated[str, Field(pattern=r"^W[0-9]{1,15}$")], limit: Limit = 10):
        return tools.run_request(http, lambda: openalex_page({"filter": f"cites:{work_id}"}, limit))

    def openalex_referenced(work_id: Annotated[str, Field(pattern=r"^W[0-9]{1,15}$")], limit: Limit = 10):
        def request():
            body = md.obj(get("openalex", f"/works/{work_id}", {"select": "id,referenced_works"}))
            identifiers = md.rows(body.get("referenced_works"), "openalex")
            return md.collected("openalex", [{"id": value} for value in identifiers],
                                lambda row: md.item("openalex", row["id"]), limit=limit)
        return tools.run_request(http, request)

    register(openalex_search, "Search OpenAlex work metadata by keyword.")
    register(openalex_work, "Look up an OpenAlex work by W identifier.")
    register(crossref_search, "Search Crossref citation metadata by bibliographic keywords.")
    register(crossref_work, "Look up Crossref citation metadata by DOI.")
    register(pubmed_search, "Search PubMed for matching PMIDs.")
    register(pubmed_summary, "Read publication metadata for one PMID.")
    register(semantic_scholar_search, "Search Semantic Scholar paper metadata by keyword.")
    register(semantic_scholar_paper, "Look up a Semantic Scholar paper by its 40-character paper ID.")
    register(preprint_recent, "List bioRxiv or medRxiv citation metadata for a date range.")
    register(unpaywall_lookup, "Check Unpaywall's open-access metadata for one DOI.")
    register(ror_search, "Search the Research Organization Registry by organization name.")
    register(ror_lookup, "Look up a Research Organization Registry record by its short ROR ID.")
    register(openalex_author, "Look up public OpenAlex author metadata by A identifier.")
    register(semantic_scholar_author, "Look up public Semantic Scholar author metadata by its numeric ID.")
    register(orcid_works, "List public works for a known ORCID iD.")
    register(europe_pmc_search, "Search Europe PMC citation metadata, optionally limited to preprints.")
    register(ncbi_id_convert, "Look up corresponding PMID, PMCID, and DOI identifiers in PMC.")
    register(opencitations_citations, "Find incoming or outgoing DOI citation links in OpenCitations.")
    register(arxiv_lookup, "Look up citation metadata by arXiv identifier.")
    register(openalex_citing, "List OpenAlex work metadata for papers that cite a work.")
    register(openalex_referenced, "List the OpenAlex identifiers of works referenced by a paper.")
