"""Invented metadata fixtures over the real typed MCP tools and kit HTTPS transport."""

import asyncio
import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests"))
from kit_testing import echo_server, leak_suite, stdio_probe

SPEC = json.loads((ROOT / "src/literatureagent/adapter.json").read_text())
CONTACT = "fixture-contact@example.org"
DOI = "10.5555/test-item"
WORK = {"id": "https://openalex.org/W123", "display_name": "River map"}
SEMANTIC_ID = "1" * 40
ORCID_ID = "0000-0001-2345-6789"
ATOM = """<feed xmlns="http://www.w3.org/2005/Atom"><entry>
  <id>https://arxiv.org/abs/2512.12345</id><title>River map</title>
  <author><name>Jamie Example</name></author><published>2025-12-01</published>
  </entry></feed>"""
ROR = {"id": "https://ror.org/01abcde12", "names": [{"types": ["ror_display"], "value": "River Institute"}]}
CITATIONS = [{"oci": "123-456", "citing": "doi:10.5555/source", "cited": f"doi:{DOI}"}]

# Each case uses an invented provider response, one fixed route, and an expected source record.
CASES = [
    ("openalex_search", {"query": "river map"}, "/works", {"results": [WORK], "meta": {"count": 52}},
     "https://openalex.org/W123", {"search": "river map", "per_page": "10", "mailto": CONTACT}),
    ("openalex_work", {"work_id": "W123"}, "/works/W123", WORK, "https://openalex.org/W123", {}),
    ("crossref_search", {"query": "river map"}, "/works",
     {"message": {"items": [{"DOI": DOI, "title": ["River map"]}]}}, DOI, {"query.bibliographic": "river map"}),
    ("crossref_work", {"doi": DOI}, f"/works/{DOI}", {"message": {"DOI": DOI}}, DOI, {}),
    ("pubmed_search", {"query": "river map"}, "/entrez/eutils/esearch.fcgi",
     {"esearchresult": {"idlist": ["123"], "count": "1"}}, "123", {"db": "pubmed", "term": "river map", "email": CONTACT}),
    ("pubmed_summary", {"pmid": "123"}, "/entrez/eutils/esummary.fcgi",
     {"result": {"123": {"uid": "123", "title": "River map"}}}, "123", {"id": "123"}),
    ("semantic_scholar_search", {"query": "river map"}, "/graph/v1/paper/search",
     {"total": 1, "data": [{"paperId": SEMANTIC_ID, "title": "River map"}]}, SEMANTIC_ID, {"query": "river map"}),
    ("semantic_scholar_paper", {"paper_id": SEMANTIC_ID}, f"/graph/v1/paper/{SEMANTIC_ID}",
     {"paperId": SEMANTIC_ID}, SEMANTIC_ID, {}),
    ("preprint_recent", {"server": "medrxiv", "start_date": "2025-12-01", "end_date": "2025-12-02"},
     "/details/medrxiv/2025-12-01/2025-12-02/0", {"collection": [{"doi": DOI, "title": "River map"}]}, DOI, {}),
    ("unpaywall_lookup", {"doi": DOI}, f"/v2/{DOI}", {"doi": DOI, "is_oa": True, "oa_status": "gold",
     "best_oa_location": {"license": "cc-by", "url_for_pdf": "https://example.org/paper.pdf"}}, DOI, {"email": CONTACT}),
    ("ror_search", {"name": "River Institute"}, "/v2/organizations",
     {"items": [ROR], "number_of_results": 1}, ROR["id"], {"query": "River Institute"}),
    ("ror_lookup", {"ror_id": "01abcde12"}, "/v2/organizations/01abcde12", ROR, ROR["id"], {}),
    ("openalex_author", {"author_id": "A123"}, "/authors/A123",
     {"id": "https://openalex.org/A123", "display_name": "Jamie Example"}, "https://openalex.org/A123", {}),
    ("semantic_scholar_author", {"author_id": "123"}, "/graph/v1/author/123",
     {"authorId": "123", "name": "Jamie Example"}, "123", {}),
    ("orcid_works", {"orcid_id": ORCID_ID}, f"/v3.0/{ORCID_ID}/works",
     {"group": [{"work-summary": [{"path": f"/{ORCID_ID}/work/123", "title": {"title": {"value": "River map"}}}]}]},
     f"/{ORCID_ID}/work/123", {}),
    ("europe_pmc_search", {"query": "river map", "preprints_only": True}, "/EuropePMC/webservices/rest/search",
     {"hitCount": 1, "resultList": {"result": [{"id": "PPR123", "source": "PPR", "title": "River map"}]}},
     "PPR:PPR123", {"query": "(river map) AND SRC:PPR", "resultType": "lite", "format": "json"}),
    ("ncbi_id_convert", {"identifier": "PMC123", "id_type": "pmcid"}, "/tools/idconv/api/v1/articles/",
     {"request": {"email": CONTACT}, "records": [{"requested-id": "PMC123", "pmid": 123}]}, "PMC123",
     {"ids": "PMC123", "idtype": "pmcid", "email": CONTACT}),
    ("opencitations_citations", {"doi": DOI}, f"/index/v2/citations/doi:{DOI}", CITATIONS, "123-456", {}),
    ("opencitations_citations", {"doi": DOI, "direction": "outgoing"},
     f"/index/v2/references/doi:{DOI}", CITATIONS, "123-456", {}),
    ("arxiv_lookup", {"arxiv_id": "2512.12345"}, "/api/query", ATOM,
     "https://arxiv.org/abs/2512.12345", {"id_list": "2512.12345"}),
    ("openalex_citing", {"work_id": "W456"}, "/works", {"results": [WORK]},
     "https://openalex.org/W123", {"filter": "cites:W456"}),
    ("openalex_referenced", {"work_id": "W456"}, "/works/W456",
     {"referenced_works": ["https://openalex.org/W123"]}, "https://openalex.org/W123", {}),
]


class LiteratureStatic(unittest.TestCase):
    def test_only_fixed_metadata_routes_are_declared(self):
        self.assertEqual(SPEC["tools"], "typed")
        self.assertNotIn("minimum_biorouter_version", SPEC)
        for entry in SPEC["targets"]:
            self.assertTrue(entry["base_url"].startswith("https://"))
            self.assertGreater(entry["min_interval_s"], 0)
            self.assertLessEqual(entry["max_response_bytes"], 1_000_000)
            self.assertLessEqual(entry["timeout_s"], 15)
            self.assertFalse(set(entry) & {"write_routes", "read_post_routes", "download_hosts", "base_url_env"})
            for route in entry["get_routes"]:
                self.assertNotEqual(route["path"], "/**")
                self.assertIsInstance(route["query"], list)
        self.assertEqual([entry["name"] for entry in SPEC["targets"] if "credential" in entry], ["semantic_scholar"])


@unittest.skipUnless(all(importlib.util.find_spec(name) for name in ("fastmcp", "httpx", "cryptography")),
                     "the locked MCP runtime is unavailable")
class LiteratureStdio(unittest.TestCase):
    def test_metadata_tools_on_loopback(self):
        with tempfile.TemporaryDirectory() as tmp, echo_server.EchoFleet(
            Path(tmp), leak_suite.echo_server_names(SPEC), hosts=leak_suite.echo_hosts(SPEC)
        ) as fleet:
            rewritten = leak_suite.rewrite_spec_for_echo(SPEC, fleet)
            # Keep precisely the production query allowlists. Use the kit echo fixture
            # for real request recording, with invented responses instead of raw echoes.
            for original, target in zip(SPEC["targets"], rewritten["targets"], strict=True):
                target["get_routes"] = original["get_routes"]
                target["min_interval_s"] = 0
            settings = {"LITERATURE_CONTACT_EMAIL": CONTACT}
            hook = echo_server.write_network_hook(Path(tmp) / "hook", fleet.ca.ca_file)
            rewritten_path = Path(tmp) / "routes.json"
            rewritten_path.write_text(json.dumps(rewritten))
            env = stdio_probe.clean_env({**settings, "PYTHONDONTWRITEBYTECODE": "1",
                                        "PYTHONPATH": f"{hook}:{ROOT / 'src'}"})
            startup = """
from pathlib import Path
import sys
from literatureagent import server
from literatureagent._kit.spec import load_adapter_spec
server.load_spec = lambda: load_adapter_spec(Path(sys.argv[1]).read_text())
server.main()
"""
            original_reply = echo_server._Handler._reply
            selected = [None]

            def reply(handler, status, content_type, payload, **kwargs):
                fixture = selected[0]
                if fixture is not None:
                    status, content_type, payload = fixture
                return original_reply(handler, status, content_type, payload, **kwargs)

            async def calls():
                async with leak_suite.stdio_session(
                    sys.executable, ["-c", startup, str(rewritten_path)], env=env, cwd=str(ROOT),
                    log_file=Path(tmp) / "stderr.log"
                ) as session:
                    listed = await session.list_tools()
                    expected = {"literature_status"} | {f"literature_{case[0]}" for case in CASES}
                    self.assertEqual(set(listed), expected)
                    for tool in listed.values():
                        self.assertTrue(tool["annotations"]["readOnlyHint"])
                        self.assertFalse(tool["annotations"]["destructiveHint"])
                    for name, params, path, body, source_id, query in CASES:
                        with self.subTest(tool=name, params=params):
                            fleet.log.clear()
                            selected[0] = (
                                200, "application/atom+xml" if isinstance(body, str) else "application/json",
                                (body if isinstance(body, str) else json.dumps(body)).encode(),
                            )
                            call = await session.call(f"literature_{name}", params)
                            self.assertFalse(call.is_error, call.text)
                            self.assertNotIn(CONTACT, call.text)
                            self.assertNotIn("paper.pdf", call.text)
                            result = json.loads(call.text)
                            self.assertEqual(result["count"], 1)
                            self.assertEqual(result["items"][0]["source"]["id"], source_id)
                            if name == "openalex_search":
                                self.assertTrue(result["truncated"])
                                self.assertEqual(result["items"][0]["title"], "River map")
                            sent, = fleet.log.snapshot()
                            self.assertEqual((sent.method, sent.path), ("GET", path))
                            self.assertLessEqual(query.items(), dict(sent.query).items())
                    for record, message in [
                        ({"doi": DOI, "is_oa": True}, "without a verified location"),
                        ({"doi": DOI, "is_oa": None}, "did not verify"),
                        ({"doi": "10.5555/other", "is_oa": False}, "did not verify"),
                    ]:
                        selected[0] = (200, "application/json", json.dumps(record).encode())
                        error = await session.call("literature_unpaywall_lookup", {"doi": DOI})
                        self.assertTrue(error.is_error)
                        self.assertIn(message, error.text)
                    selected[0] = (200, "application/json", json.dumps({"doi": DOI, "is_oa": False}).encode())
                    closed = await session.call("literature_unpaywall_lookup", {"doi": DOI})
                    self.assertFalse(closed.is_error, closed.text)
                    self.assertIs(json.loads(closed.text)["items"][0]["fields"]["is_open_access"], False)
                    fleet.log.clear()
                    for bad in ({"doi": "River map"}, {"doi": "https://doi.org/10.5555/test-item"}):
                        self.assertTrue((await session.call("literature_unpaywall_lookup", bad)).is_error)
                    self.assertEqual(fleet.log.snapshot(), [])
                    for code, payload, message in [
                        (200, b"Rate exceeded.", "rate limit exceeded"),
                        (200, b"x" * 500_001, "response exceeded the size limit"),
                        (503, b"Delayed upstream metadata", "upstream returned HTTP 503"),
                    ]:
                        selected[0] = (code, "text/plain", payload)
                        error = await session.call("literature_openalex_work", {"work_id": "W123"})
                        self.assertTrue(error.is_error)
                        self.assertIn(message, error.text)
                        self.assertNotIn("Delayed upstream metadata", error.text)

            with patch.object(echo_server._Handler, "_reply", reply):
                asyncio.run(asyncio.wait_for(calls(), 90))
