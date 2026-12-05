"""Select public citation fields from bounded scholarly API responses."""

from datetime import date
import re
from typing import Any
from xml.etree import ElementTree

from literatureagent._kit import results
from literatureagent._kit.safe_http import RequestRefused, SafeHttpClient

MAX_ITEMS = 25


def response_body(http: SafeHttpClient, service: str, path: str, query=None, accept=None):
    response = http.read(service, path, query=query, accept=accept)
    body = response["body"]
    messages = [body] if isinstance(body, str) else [obj(body).get(key) for key in ("message", "error")]
    if response["status_code"] == 429 or any(
        isinstance(message, str) and message.strip().casefold() == "rate exceeded." for message in messages
    ):
        raise RequestRefused(f"{service}: rate limit exceeded. Wait before trying again.")
    if not response["ok"]:
        raise RequestRefused(f"{service}: upstream returned HTTP {response['status_code']}.")
    if response["truncated"]:
        raise RequestRefused(f"{service}: the response exceeded the size limit. Try a narrower query.")
    return body


def obj(value: Any) -> dict:
    return value if isinstance(value, dict) else {}


def array(value: Any) -> list:
    return value if isinstance(value, list) else []


def text(value: Any) -> str | None:
    if isinstance(value, str) and value.strip():
        return value
    return None


def first(value: Any) -> str | None:
    return next((entry for entry in array(value) if text(entry)), None)


def rows(value: Any, service: str) -> list:
    if not isinstance(value, list):
        raise RequestRefused(f"{service}: the provider response did not contain the expected metadata list.")
    return value


def record_count(value: Any) -> int | None:
    if type(value) is int and value >= 0:
        return value
    if isinstance(value, str) and re.fullmatch(r"[0-9]{1,12}", value):
        return int(value)
    return None


def item(service, identifier, *, title=None, author=None, **fields):
    if type(identifier) not in (str, int) or not results.framed_label(str(identifier), 200):
        return None
    fields = {k: v for k, v in fields.items() if type(v) in (str, int, bool, float)}
    return results.item(service=service, item_id=identifier, title=text(title), author=text(author),
                        fields=fields)


def collected(service, raw, transform, *, limit=MAX_ITEMS, total=None):
    page = raw[:limit]
    entries = [entry for source in page if (entry := transform(obj(source))) is not None]
    omitted = len(page) - len(entries)
    result = results.items_result(service, entries, truncated=bool(
        omitted or len(raw) > limit or (type(total) is int and total > len(raw))
    ))
    if omitted:
        result["omitted_records"] = omitted
    return result


def singleton(service, raw, transform):
    entry = transform(obj(raw))
    if entry is None:
        raise RequestRefused(f"{service}: the provider response did not identify a record.")
    return results.items_result(service, [entry])


def openalex_work(record):
    return item("openalex", record.get("id"), title=record.get("display_name"),
                doi=record.get("doi"), year=record.get("publication_year"),
                type=record.get("type"), cited_by_count=record.get("cited_by_count"))


def crossref_work(record):
    authors = []
    for author in array(record.get("author"))[:10]:
        person = obj(author)
        name = " ".join(filter(None, [text(person.get("given")), text(person.get("family"))]))
        if name:
            authors.append(name)
    published = array(obj(record.get("published")).get("date-parts"))
    parts = array(published[0]) if published else []
    year = parts[0] if parts else None
    return item("crossref", record.get("DOI"), title=first(record.get("title")),
                author=", ".join(authors), journal=first(record.get("container-title")),
                year=year, type=record.get("type"))


def pubmed_summary(record):
    authors = [text(obj(author).get("name")) for author in array(record.get("authors"))[:10]]
    return item("pubmed", record.get("uid"), title=record.get("title"),
                author=", ".join(filter(None, authors)), journal=record.get("fulljournalname"),
                publication_date=record.get("pubdate"))


def semantic_paper(record):
    authors = [text(obj(author).get("name")) for author in array(record.get("authors"))[:10]]
    return item("semantic_scholar", record.get("paperId"), title=record.get("title"),
                author=", ".join(filter(None, authors)),
                doi=obj(record.get("externalIds")).get("DOI"),
                year=record.get("year"), venue=record.get("venue"),
                is_open_access=record.get("isOpenAccess"))


def preprint(record):
    return item("biorxiv", record.get("doi"), title=record.get("title"), author=record.get("authors"),
                date=record.get("date"), version=record.get("version"),
                category=record.get("category"), server=record.get("server"))


def unpaywall(record):
    location = obj(record.get("best_oa_location"))
    return item("unpaywall", record.get("doi"), title=record.get("title"),
                year=record.get("year"), journal=record.get("journal_name"),
                is_open_access=record.get("is_oa"), oa_status=record.get("oa_status"),
                host_type=location.get("host_type"), license=location.get("license"),
                version=location.get("version"))


def ror(record):
    names = array(record.get("names"))
    name = next((obj(n).get("value") for n in names if "ror_display" in array(obj(n).get("types"))), None)
    locations = array(record.get("locations"))
    geonames = obj(obj(locations[0]).get("geonames_details")) if locations else {}
    return item("ror", record.get("id"), title=name, country=geonames.get("country_name"),
                city=geonames.get("name"), status=record.get("status"))


def openalex_author(record):
    return item("openalex", record.get("id"), title=record.get("display_name"),
                works_count=record.get("works_count"), cited_by_count=record.get("cited_by_count"))


def semantic_author(record):
    return item("semantic_scholar", record.get("authorId"), title=record.get("name"),
                papers=record.get("paperCount"), citations=record.get("citationCount"))


def orcid_work(record):
    data = array(record.get("work-summary"))
    if not data:
        return None
    summary = obj(data[0])
    title = obj(obj(summary.get("title")).get("title")).get("value")
    journal = obj(summary.get("journal-title")).get("value")
    year = obj(obj(summary.get("publication-date")).get("year")).get("value")
    return item("orcid", summary.get("path"), title=title, journal=journal, year=year, type=summary.get("type"))


def europe_pmc(record):
    identifier = record.get("id")
    source = record.get("source")
    if not text(identifier) or not text(source):
        return None
    return item("europe_pmc", f"{source}:{identifier}", title=record.get("title"),
                author=record.get("authorString"), doi=record.get("doi"), pmid=record.get("pmid"),
                pmcid=record.get("pmcid"), year=record.get("pubYear"),
                journal=record.get("journalTitle"))


def ncbi_id(record):
    return item("ncbi_id_converter", record.get("requested-id"), doi=record.get("doi"),
                pmid=record.get("pmid"), pmcid=record.get("pmcid"), status=record.get("status"))


def citation(record):
    return item("opencitations", record.get("oci"), citing=record.get("citing"),
                cited=record.get("cited"), creation=record.get("creation"))


def atom_entries(body):
    if not isinstance(body, str) or "<!DOCTYPE" in body or "<!ENTITY" in body:
        raise RequestRefused("arxiv: expected an Atom metadata feed.")
    try:
        feed = ElementTree.fromstring(body)
    except ElementTree.ParseError:
        raise RequestRefused("arxiv: the Atom metadata feed could not be read.") from None
    atom = "{http://www.w3.org/2005/Atom}"
    if feed.tag != f"{atom}feed":
        raise RequestRefused("arxiv: expected an Atom metadata feed.")
    entries = []
    for entry in feed.findall(f"{atom}entry")[:MAX_ITEMS]:
        identifier = entry.findtext(f"{atom}id")
        if identifier and identifier.partition("#")[0] in ("http://arxiv.org/api/errors", "https://arxiv.org/api/errors"):
            raise RequestRefused("arxiv: the provider did not accept this identifier.")
        authors = [author.findtext(f"{atom}name") for author in entry.findall(f"{atom}author")[:10]]
        projected = item("arxiv", identifier, title=entry.findtext(f"{atom}title"),
                         author=", ".join(filter(None, authors)), published=entry.findtext(f"{atom}published"),
                         updated=entry.findtext(f"{atom}updated"))
        if projected is None:
            raise RequestRefused("arxiv: the Atom metadata feed contained a record without an identifier.")
        entries.append(projected)
    return results.items_result("arxiv", entries)


def iso_date(value: str) -> date:
    try:
        parsed = date.fromisoformat(value)
    except ValueError:
        raise RequestRefused("Enter a date in YYYY-MM-DD format.") from None
    if parsed.isoformat() != value:
        raise RequestRefused("Enter a date in YYYY-MM-DD format.")
    return parsed
