# Acceptance criteria

| Area | Acceptance evidence |
|---|---|
| Public site | All approved pages and error routes work across viewport sizes. Contact links, claims and prices reflect verified settings. Checklist prints cleanly. |
| Languages | English, Persian, Punjabi and Simplified Chinese resolve with correct lang/dir, preference behavior, localized validation and truthful sitemap/hreflang coverage. |
| Quote | Guest submits four required fields without autocomplete. Supported photos respect count, size and image constraints. Concurrent retries yield one reference. Email failure preserves lead. |
| Staff | Password plus TOTP and recovery work. Direct requests cannot bypass MFA or view private photos. Manager can search, filter, mark Contacted, add notes, export and retry. Sensitive actions are audited. |
| Editorial | Manager can update specified public content. Preview is protected. AI drafts require approval. Superseded translations are flagged. |
| Chat | Knowledge-based answers and fallback work in all locales. Only structured confirmed requests create leads. Sessions and histories remain isolated. |
| Integration | Local workflows work offline with fixtures or disabled states. Real providers require approved configuration and activation. Google review selection follows current permitted display rules. |
| Privacy | Retention dry-run identifies eligible records. Authorized purge and restored backup enforce deletions and holds. Exports and analytics protect customer data. |
| Accessibility and performance | Automated checks plus manual accessibility review target WCAG 2.2 AA. Record Core Web Vitals with device, network and environment. |
| Release | Approved content, legal review, backup restore, monitoring, HTTPS, operations and owner acceptance are recorded before release. |

Phase 0 acceptance is a coherent, traceable documentation set with explicit implementation boundaries, proposed behavior and open launch dependencies.

## Cinematic client demo

The owner accepted the redesign on December 27, 2026. **12 of 12 checks passed.** The review covered the working tree on `feature/3d-motion-experience` with baseline `c854eef`.

| Milestone | Scope | Client demo status |
|---|---|---|
| A | Automatic hero and persistent 3D scene | Complete and accepted |
| B | Six connected, reversible chapters | Complete and accepted |
| C | Service carousel and homepage redesign | Complete and accepted |
| D | Integrated browser and regression verification | Complete and accepted |

| Owner check | Result |
|---|---|
| Hero animates automatically before scrolling | Pass |
| Hero matches the video-inspired aesthetic | Pass |
| 3D models meet the intended premium quality | Pass |
| House opening and packing are clearly visible | Pass |
| Truck loading feels natural and connected | Pass |
| Transportation scene is visually impressive | Pass |
| Unpacking and destination reveal work correctly | Pass |
| Forward and reverse scrolling feel smooth | Pass |
| Mobile experience is attractive and usable | Pass |
| Service carousel works correctly | Pass |
| Fictional quote submission succeeds | Pass |
| Customer reference matches the staff dashboard | Pass |

The [verification checkpoint](PROJECT_STATUS.md#cinematic-verification-checkpoint) records the previous 41 Django and three motion test passes. Physical-device performance, GPU memory, Lighthouse and field Core Web Vitals remain open for production.
