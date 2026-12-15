---
name: federation-uxi-design-to-code-review
description: Reconcile a trusted design artifact with current application source and propose reviewable changes without direct repository or production mutation.
---

# Design-to-code review
1. Inspect the authorized design artifact digest, target repo/branch/revision, existing component and token owners, allowed paths, accessible states and current implementation. Never execute imported plugin or model-generated code to inspect a design.
2. Map the design tree to existing components and styles; record differences in layout, interactions, data bindings, failure states and responsive behavior. Identify missing backend contracts instead of inventing them.
3. Produce a minimal staged-diff proposal and test plan; specify new dependencies as candidates with license, pin, platform and offline fallback requirements. Preserve public API, security and identity boundaries.
4. An authorized execution service must revalidate target, grant, lease, and artifact integrity before applying; deny mismatches and stale revisions. Report actual build, screenshot, functional and rollback checks, not hypothetical results.
5. Return design source digest, proposed files, acceptance criteria and unresolved issues. No direct push, merge, deploy or tool execution is authorized by this skill.
