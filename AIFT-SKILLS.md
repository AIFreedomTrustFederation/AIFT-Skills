# AIFT Skills registry

This repository packages five upstream Gemini skills and a Federation-specific wrapper. The canonical upstream revision and file hashes are in `registry.json`. Google upstream files retain their license; see `licenses/google-gemini/`. Do not relicense third-party code. Federation wrapper is a separate contribution; its licensing is subject to Federation policy.

## Operations

- `python3 -B tools/gemini_registry.py validate` checks registered files, hashes and basic SKILL.md structure. It is not a full YAML or security audit.
- `python3 -B tools/test_registry.py` runs offline fixture tests.
- `python3 -B tools/gemini_registry.py sync --revision FULL_SHA` imports a selected upstream revision; omit the revision to discover current upstream main. Review every candidate in a PR. No imported scripts are run by sync.
- After review and merge, clone the canonical main and run `python3 -B tools/gemini_registry.py install /path/to/project` to copy skills into `.agents/skills`. The client must support that directory. The installer copies upstream notices to `.agents/skills-licenses/google-gemini`; preserve them when redistributing. Existing differing installs fail closed rather than being overwritten; use a clean project or explicitly reconcile files.
- For a manual update, start from a clean main, make a feature branch, sync, validate, run tests, push and open a PR. Never overwrite a remote branch.
- Daily Actions sync discovers updates. Configure a narrowly scoped GitHub credential named `AIFT_SKILLS_SYNC_TOKEN` with contents and pull-request write permissions to permit update PRs and normal PR CI triggering. No secret is needed for validation. Never commit credentials. If the secret is absent, a changed upstream fails with a configuration error. Configure branch protections and independent reviewers through existing Federation governance; the workflows do not automatically merge.
- To roll back, revert the reviewed import commit via a PR; install from a verified checkout of that rollback.

## Runtime and integration status

The optional SDK wrapper requires `google-genai` installed in a separate Python environment and `GEMINI_API_KEY` supplied at runtime. SDK installation and live cloud tests are deliberately opt-in. Provider charges and quotas apply; a single request and output-token cap are not a monetary budget guarantee. Upstream skills may describe paid capabilities and tools not present on Termux. Use the existing inference gateway, Hermes, Aetherion, Mysterion and MCP adapters when implemented and independently validated. This registry does not deploy them, provide remote access, or grant agents permission to spend or publish.

Coordination ledger: https://github.com/AIFreedomTrustFederation/www.aifreedomtrust.com/issues/82
