---
name: literature-evidence
description: Use LiteratureAgent when working with scientific literature data, APIs, local tools, provenance, or reproducibility checks from inside BioRouter.
license: Apache-2.0
user-invocable: false
---

# LiteratureAgent Skill

Use this extension when a claim needs live literature metadata, DOI/PMID validation, citation freshness checks, or bibliographic provenance.

## Operating rules

- Start with `get_literatureagent_status` to confirm configured API targets, optional credentials, and command availability.
- Use `list_literatureagent_api_targets` before constructing API paths.
- Prefer read-only `GET` API calls while exploring.
- Do not use mutation-capable API methods unless the user explicitly approves the exact platform, resource, and expected side effect.
- Use `plan_literatureagent_command` before local or remote execution.
- Do not run `run_literatureagent_command` unless the user has approved the exact command, arguments, working directory, and side effects.
- Preserve accession IDs, DOIs, PMIDs, PMCID, versions, timestamps, file paths, command lines, and URLs in final reports.
- Never print API tokens, passwords, bearer headers, cookies, SSH keys, or session secrets.
