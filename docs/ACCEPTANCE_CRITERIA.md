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

## Phase 4 owner review

- Follow desktop and mobile navigation, breadcrumbs and quote links. Check the original hero, skip, playback, reverse scrolling and carousel. Follow a card title and a city chip.
- Compare the seven service pages and seven city pages. Check related links, preparation guidance and localized destinations.
- Check team experience, contact hours and the quote-only contact path. Confirm there are no invented prices, reviews or articles.
- Use the keyboard to open FAQ answers. Mark checklist tasks and inspect the native print preview in English and Persian. Confirm all five time periods print without navigation.
- Review privacy and terms as drafts. Check the four languages and mobile RTL. Switch languages on a detail page and with a partially filled quote.
- Submit a fictional quote and compare the reference in the English local staff dashboard. Verify a separate session cannot read the confirmation.

The December 29 technical run covered 79 Django and three motion tests. Browser evidence includes services, tablet and Persian residential details, a Persian city page, Chinese checklist, Punjabi FAQ, Persian terms and the homepage. Native print preview, Docker startup and human linguistic review remain open.

## Phase 4.9 owner review

The original Phase 4 acceptance passed 30/30 including English and Persian native print previews. Review the additional work before closure.

- Compare residential, office and specialty guidance. Follow the related services, areas, pricing and estimate links.
- Check city-specific access advice, team experience, the expanded FAQ and the difference between estimates and bookings.
- Inspect the new homepage sections after the carousel. Verify playback and reverse scrolling on a representative device.
- Check the empty reviews and blog states. Open /_preview/trust/ in local development and use the keyboard to expand the illustration and transcript. Confirm the fictional labels.
- Review the [editorial plan](editorial/BRIEFS.md) and five linked drafts. Confirm the articles remain unpublished.
- Switch languages on a detail page, inspect mobile RTL and check a fictional quote through confirmation and the local staff dashboard.

Browser checks covered 1440 × 900, 768 × 1024, 390 × 844 and 320 × 844. Evidence is in .phase49-evidence/. The keyboard opened the service question and preview illustration. The six scroll positions, reverse navigation, carousel and simulated reduced motion worked. No unexpected console errors or horizontal overflow appeared in sampled views. Native video playback awaits eligible media. No new checklist print verification was necessary.

## Phase 4.10 owner retest

The original 30/30 acceptance stands. Phase 4.9 failed with 6/20 passed, 14 failed and zero pending. The following checks formed the corrective review.

1. Compare residential, commercial and long-distance pages. Check packing, storage, removal and specialty examples, pricing factors and estimate links.
2. Open all seven cities. Check each local question, access advice, commercial guidance, related services and nearby areas.
3. Scroll past the carousel. Check the introduction, reasons to choose MoveMate, process, reviews, videos, areas, pricing, articles, FAQ and final CTA.
4. Check the three clearly labelled Google layouts. Confirm the stars are examples, aggregate values are empty and the profile button is disabled.
5. Check the three portrait video positions. Confirm they show illustrations and unavailable controls.
6. Open all five drafts from /en/blog/ and the three homepage cards. Follow the related articles, checklist and quote links. Check that the English body is labelled in the other locales.
7. Test footer columns at desktop and mobile widths. Check Persian RTL, the estimate wording, keyboard focus and horizontal overflow.
8. Test the cinematic controls, reverse scroll and carousel. Submit fictional details locally and compare the staff reference. Confirm an unrelated session cannot read the confirmation.
9. Verify the external demo hides drafts and placeholders. Check that staff and admin remain inaccessible. Run the full PostgreSQL regression and Compose smoke check.

Browser evidence is in .phase410-evidence/. Qualified translation review, genuine provider data and consented media remain outstanding.

## Phase 4.11 owner retest

Phase 4.10 passed 21/24 with zero failures and three pending. The following checklist guided the final retest.

1. Open each localized homepage. Confirm the moving process flows directly into the review section. Check the three article cards and destinations.
2. Open all five articles from the blog. Switch languages on each article and check that the title, complete text, links and direction match the locale. The English-only notice should be absent.
3. Inspect the bordered card on desktop and a 320px phone. Check balanced spacing, list indentation, related links, the Persian footer and horizontal overflow.
4. Run the PostgreSQL suite with explicit testing settings and verify the live roles. Confirm localized previews remain unavailable on the external demo and production routes.

## Phase 4 final owner acceptance

December 30, 2026. The owner accepted the final local implementation with no observations.

| Review | Passed | Failed | Pending |
| --- | ---: | ---: | ---: |
| Original Phase 4 | 30/30 | 0 | 0 |
| Initial Phase 4.9, superseded by corrections | 6/20 | 14 | 0 |
| Initial Phase 4.10 | 21/24 | 0 | 3 |
| Phase 4.11 corrective retest | 7/7 | 0 | 0 |
| Effective Phase 4.10 after retest | 24/24 | 0 | 0 |

All seven final corrective checks passed.

1. Both unwanted educational sections were removed from the homepage.
2. All three homepage article cards were visible and linked correctly.
3. All five articles displayed complete Persian, Punjabi and Simplified Chinese bodies.
4. Article padding and reading layout were satisfactory.
5. Persian article RTL alignment was correct.
6. Persian footer alignment and contrast were satisfactory.
7. Expanded pages had no mobile clipping or horizontal overflow.

The owner-local Docker and PostgreSQL checks passed. The [technical record](PROJECT_STATUS.md#phase-4-closure) covers 111 Django passes, three non-blocking staticfiles warnings, three motion passes and 20 successful localized article routes. Git closure awaits the owner. Phase 5 requires separate authorization.

## Phase 5 owner review

1. Check the single-page form in all four languages and at phone width. Switch languages mid-form and verify text preservation and photo reselection.
2. Submit fictional details with and without photos. Try invalid dates, phone numbers, unsupported files and oversized attachments.
3. Check confirmation and the staff reference, details, photo download and status change. Repeat a submission with the same form key and check that only one lead exists.
4. Verify the container checks in README, including the private volume after recreation. Confirm the public homepage, carousel and external restrictions remain intact.

The owner passed 29/29 checks with zero failures and zero pending. Container verification passed. The original review raised one staff ordering observation.

## Phase 5.10 focused owner retest

1. Confirm every New quote precedes every Contacted quote in the unfiltered list.
2. Submit a fictional quote and confirm it appears first among New requests.
3. Mark it Contacted and reopen the list. Confirm it follows all remaining New requests and sits in the Contacted group according to its original submission time.

**December 31, 2026 — 3/3 PASS.** The owner confirmed all three behaviors above. The ordering observation is resolved. There were zero failures, zero pending checks and no additional observations.

The combined result is **32/32** across the original and corrective reviews. The nine implementation milestones and Phase 5.10 are accepted for local development. The [final verification record](PROJECT_STATUS.md#phase-5-closure) distinguishes the 133 native PostgreSQL passes from the earlier 132 Docker passes and three warnings. The owner subsequently completed Git closure at `a28fdce`.

## Sprint 1 owner walkthrough

**December 31, 2026 — 26/26 PASS.** The owner confirmed zero failures, zero pending checks and zero outstanding functional observations. The interactive counter stopped at 25. The owner explicitly confirmed check 26. The accepted walkthrough below records the actual scope.

The local [startup](../README.md#sprint-1-startup) uses fictional records and Mailpit at `http://127.0.0.1:8025/`.

1. Check all six services with `docker compose ps`. Verify `/health/`.
2. Submit `/en/quote/` once. Verify one confirmation reference and one new request.
3. Confirm a customer acknowledgement with the same reference, date and no booking promise.
4. Confirm the English company message at sales@example.test, without photos or addresses.
5. Repeat with `/fa/quote/`, `/pa/quote/` and `/zh-hans/quote/` using fresh forms. Check the stored language, Persian RTL and both email formats.
6. Compare the two separate delivery states for each request. Check the reference and attempt count.
7. Stop Mailpit with `docker compose stop mailpit`, submit another fictional quote and check the retry state. Restart with `docker compose start mailpit`. Verify recovery without duplicate submissions. If uncertain, check Mailpit before any retry.
8. Sign in at `/staff/login/` with a local staff account. Try an incorrect password first.
9. Enroll using the QR, enter the current code and store recovery codes privately. Verify the next login requires MFA.
10. Sign out and use one recovery code. Repeat the login and confirm that the same code fails.
11. Check a separate browser session for denied dashboard, export and photo access. Verify password-only access remains blocked.
12. Compare total, New, Contacted, today, seven-day and notification attention counts at `/staff/`.
13. Search by reference and name. Apply date and status filters, then clear.
14. Check 25 rows per page with enough fictional records. With fewer, verify the single-page indicator and use the automated multi-page test.
15. Verify pagination with sufficient records.
16. Confirm New before Contacted and newest first within each group.
17. Open a request and compare its contact, move details, language and Pacific timestamp.
18. Add an internal note and reload.
19. Mark Contacted and check the saved status and position.
20. Download the synthetic photo through its protected link.
21. Inspect attempt history and confirm a deliberate resend.
22. Export a filtered CSV.
23. Check relevant actions at `/staff/audit/`.
24. Check the staff list and details on a narrow viewport.
25. Verify a separate session cannot access the original confirmation.
26. Verify the cinematic homepage and public quote experience.

| Area | Passed |
|---|---:|
| Infrastructure and notifications | 7/7 |
| Authentication and security | 4/4 |
| Staff dashboard | 8/8 |
| Operations and existing functionality | 6/6 |
