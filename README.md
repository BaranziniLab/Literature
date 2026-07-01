# LiteratureAgent

MCP access to PubMed, Crossref, OpenAlex, Semantic Scholar, bioRxiv/medRxiv, and Unpaywall-style literature metadata for citation verification and evidence review.

This repository is a BioRouter `.brxt` extension following the same root-manifest, Python-package, and bundled-skill convention used by `SPOKEAgent` and `UCSFOMOPAgent`.

## Tools

- `get_literatureagent_status`: show configured environment, API targets, and local command availability without revealing secrets.
- `list_literatureagent_api_targets`: list named external API bases.
- `call_literatureagent_api`: call a guarded API endpoint; write-capable HTTP methods require `allow_mutation=true`.
- `plan_literatureagent_command`: inspect whether a local command is allowlisted and what approval is needed.
- `run_literatureagent_command`: run an allowlisted command without shell expansion after explicit `allow_execute=true` approval.
- `summarize_literatureagent_resource`: summarize a JSON payload or export while preserving provenance fields.

## Configuration

| Variable | Required | Secret | Purpose |
|---|---:|---:|---|
| `LITERATURE_CONTACT_EMAIL` | false | false | Contact email for APIs that request polite identification |
| `SEMANTIC_SCHOLAR_API_KEY` | false | true | Optional Semantic Scholar API key |
| `LITERATURE_LOG_LEVEL` | false | false | Logging level |


## Build

```bash
uv sync
scripts/build_brxt.sh
```

The bundle is written to `dist/literatureagent.brxt`.

## Install in BioRouter

```bash
biorouter extension install dist/literatureagent.brxt
```

## License

Apache-2.0. See `LICENSE`.
