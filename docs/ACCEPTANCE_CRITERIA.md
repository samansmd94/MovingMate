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

## Phase 3 planned acceptance

This checklist defines the original scope. The results below distinguish local acceptance from production publication requirements.

| Area | Evidence required |
|---|---|
| Routing | Django tests cover all four home, quote and confirmation URLs, direct links overriding preferences, invalid codes, legacy links, locale-aware anchors and safe redirects. Health and staff routes stay separate. External staff and admin paths return 404 with and without prefixes. |
| Preferences | Browser tests cover first visit, dismissal, repeat visits, switching from the header, keyboard focus, mobile navigation, disabled JavaScript and crawler access. Reject tampered preferences, unsafe return URLs and missing CSRF tokens. |
| Content | Check compiled catalogs for missing or fuzzy public strings. Review translated copy, metadata, accessibility labels and playback states in all four languages. Ensure no drafts appear publicly. |
| Quotes | Submit fictional forms in each locale. Verify translated errors, preserved invalid input, phone normalization, Vancouver dates, consent, session-bound confirmation and identical references after switching languages. Check anonymous confirmation access and signed-out staff restrictions. |
| Publication | Test unpublished edits, new published revisions, stale and missing translations, human reapproval and AI draft exclusion. Check reciprocal alternates and self-canonicals for approved pages only. Verify private and demo noindex behavior. |
| Layout and motion | Check desktop, tablet and phone down to 320 px with realistic text. Verify Persian RTL, mixed-direction fields, glyph coverage, keyboard and touch carousel navigation, all six chapters in both directions, reduced motion and unavailable WebGL. Compare English against accepted screenshots. Check contrast, focus, clipping, horizontal overflow and layout shifts. |
| Regression | Run focused locale tests, existing Django and motion suites, build, migration consistency, lint and whitespace checks. Record actual results and owner signoff. |

## Phase 3 acceptance checkpoint

Technical verification on December 28, 2026 covered 52 Django cases and three motion tests. Browser checks used the actual development server with 1440 × 900, 390 × 844 and 320 × 844 viewports. All four homepages fit their viewport. The Persian journey reached chapters 1–6 then reversed to 3. The next carousel control moved the RTL track. The mobile selector changed language. A fictional unfinished Chinese quote retained its name and invalid phone on switching to Persian, where the validation message appeared in Persian. Simulated reduced motion and unavailable WebGL showed six illustrated chapters. Only the intentional WebGL failure produced renderer diagnostics. Confirmation and dashboard reference matching were tested with Django's isolated database.

Evidence is in the ignored .phase3-evidence directory. Use fa-final.jpg, mobile-fa.jpg, pa.jpg, zh-final.jpg and quote-final.jpg. Earlier pictures there show intermediate states.

The original review procedure follows. Visit the root in a fresh browser, choose each language and return to check persistence. Check keyboard dismissal and focus return, selector layout, glyphs, captions and the journey at mobile widths. Submit a fictional quote in each locale, compare the confirmation with local staff and verify that a separate session cannot read the reference. Review translations with qualified speakers before adding approval records.

## Phase 3.8 owner retest

On December 28, 2026, the owner accepted Phase 3 and milestone 3.8 for local development. The initial 21/24 result reached **24/24 PASS** after correction. The final retest was **5/5 PASS** with no owner observations.

- First-visit language dialog passed.
- Escape, dismissal and focus passed.
- Explicit localized URL precedence passed.
- Persian translation refinement passed.
- Brief visual regression passed.

Technical verification passed 56 Django tests and three motion tests. All three gettext catalogs compiled. The review covered 396 entries and revised 249. The [glossary](TRANSLATION_GLOSSARY.md) records the approved terminology. Qualified linguistic approval remains pending for all three catalogs.

The retest procedure is retained for future regression checks.

1. Clear the site language cookie or use a fresh private window. Visit / and then try a direct homepage in a separate fresh window. Confirm the centered dialog shows all four choices and the active locale is selected. Choose a language and verify the same choice on refresh and return.
2. On desktop and mobile, use Tab and Shift+Tab to cycle through the modal. Highlight a different language and press Escape. Verify that focus returns to the visible language selector or mobile menu, scrolling resumes and the original page language persists. Repeat with Dismiss.
3. Save Persian and open /en/, save English and open /fa/, save Chinese and open /pa/, then save Punjabi and open /zh-hans/. Check quote/ and the session-bound quote/received/ routes with a fictional submission. A separate session must redirect to the localized form.

The local browser verified direct and root entry, selection, dismissal by Escape, keyboard wrapping, restored focus, scrolling, the four conflicting homepage examples and responsive text at 1440 × 900, 390 × 844 and 320 × 844. Django tests covered all 12 conflicting combinations for the homepage, quote and confirmation. Qualified speakers still need to review all three catalogs in context.
