---
name: federation-uxi-responsive-design
description: Review and propose adaptable mobile, tablet, and desktop interfaces against existing Federation design and accessibility standards.
---

# Responsive design
1. Inspect the exact target revision, existing components, accepted design tokens, content and required interactions. Identify real route and supported viewport/platform; do not create a competing shell.
2. Produce a scoped layout plan covering 320 CSS px, intermediate/tablet and desktop widths, landscape, large text, long content, keyboard navigation, visible focus, reduced motion and loading/error/offline states. Use native platform equivalents for mobile.
3. Prefer existing CSS/layout APIs and tokens; preserve interaction semantics and useful content. Check wrapping, overflow, hit targets and scroll traps. No palette invention or fake operational state.
4. Return proposed files, acceptance matrix, expected screenshots or observable checks, resource needs and rollback. If an approved preview/test tool exists, read its output and report exact viewport and test status. Otherwise mark tests not run.
5. Design proposals are read-only by default. Apply source changes only through an existing exact-target authorized engineering job and independently verify the resulting revision.
