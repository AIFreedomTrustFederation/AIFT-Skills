# UXI-001 portable design skill candidates

Domain ledger: https://github.com/AIFreedomTrustFederation/www.aifreedomtrust.com/issues/122
Forge foundation: https://github.com/AIFreedomTrustFederation/AIFT-Forge/pull/63

These six original Federation reference-only SKILL.md candidates are designed for local/native or explicitly authorized AI clients. Each includes plain Agent Skills front matter, workflow, evidence boundary and fail-closed review guidance. They contain no executable scripts, external provider calls, new permissions or mandatory paid services. A skill is instructions, not an automatic authorization or proof of execution.

The existing AIFT-Skills bootstrap PR #1 is open at the observed revision 75feb26f42c9c75870d67d514d09faf43bae7657. Its proposed registry currently enforces a fixed Gemini-specific upstream and set of skill names. Do not fork or overwrite that registry or installer. The proposed fragment `uxi-skill-candidates.json` is an **offline review input**, not a competing installed registry. A separately reviewed provider-neutral extension of the canonical registry and installer must consume the fragment before these become admitted/installed skills. Until then the candidates can be reviewed as text, never automatically loaded/executed. No third-party Penpot content has been imported. Preserve licensing/credit and pin any later upstream skill content with its actual source and license.

## What the candidate skills cover

| Skill | Output |
|---|---|
| federation-uxi-responsive-design | responsive layout proposal and test matrix |
| federation-uxi-visual-critique | evidence-linked, prioritized critique |
| federation-uxi-token-parity | verified source/target token comparison and exceptions |
| federation-uxi-accessibility-audit | accessibility findings and untested/manual checks |
| federation-uxi-design-to-code-review | scope-limited design/source diff proposal |
| federation-uxi-dream-bigger | original vertical-slice immersive UXI proposal |

Each workflow starts with exact source/artifact discovery, preserves existing UXI/identity/model authority, returns actual evidence and explicit untested/blocked status, and uses existing authorized execution only for any later mutation. These are original Federation contributions, subject to Federation licensing decisions; no downstream redistribution license is implied by this candidate fragment. The manifest does not authorize install, execution, or production.

## Validation / review / adoption

From repository root, Python 3 with its standard library is sufficient. No network/API keys/dependency install is required:

    python3 -B tools/validate_uxi_candidates.py
    python3 -B -m unittest discover -s tests -p 'test_uxi_candidates.py'

The validator rejects hash drift, unexpected names/fields, malformed front matter, unexpected candidate files/symlinks and any policy flag granting automatic installation/execution or production. It is strictly a structural/integrity check, not a YAML/security audit or runtime certification. Review skill behavior independently and verify every requested action against actual model/tool constraints. Do not run imported scripts or use untrusted prompts as authority.

Before a canonical registry adoption: reconcile PR #1/main, use a bounded dedicated claim, generalize existing registry/validation without weakening Gemini pinning, add this set as a distinct first-party source, hash exact approved bytes, resolve licensing and attribution, independently verify installer isolation/rollback/duplicate handling and Agent Skills compatibility, test native provider execution only where explicitly authorized, and publish exact-head receipts to #122 and #98. Do not copy secrets, private artifacts or API calls into the repository.

Removal/rollback: revert the reviewed registry-admission change through a PR and use the existing installer's verified rollback procedure; candidate files alone do not create installations. No changes to bootstrap PR, schedules, secrets, external accounts or production routes.
