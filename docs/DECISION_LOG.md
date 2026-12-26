# Decision log

| Decision | Status | Rationale |
|---|---|---|
| Modular monolith with seven planned Django apps and an integrations package when needed | Approved for Phase 1 | Keep editorial entities together and isolate transactional lead and notification lifecycles. |
| Locale-prefixed URLs including English, reviewed publication snapshots and explicit fallback links | Proposed in Phase 0 | Stable direct links and predictable editorial changes. |
| Phase 5 atomic quote, attachment metadata and notification intents, with Phase 6 dispatch and recovery | Approved for Phase 1 | Preserve accepted quote submissions during Redis or email failure. |
| General-purpose quote REST endpoint deferred until a concrete consumer exists | Approved for Phase 1 | Server-rendered pages handle navigation and core progressive enhancement. |
| Quote creation, photo creation and chat inactivity anchor retention | Proposed in Phase 0 | Dates can be computed and tested deterministically. |
| 30-day backup expiration, form/API limits and paging defaults | Proposed in Phase 0 | Initial operating values for later load, privacy and restore verification. |

Open decisions include MFA package selection, final provider contracts, competitor review, permissions for live Google reviews, approved localization, business assets and contact details, and privacy review of deletion and backup behavior. Legal review and provider approval are launch gates. Hosting selection and verified pricing belong to Phase 14.

### Phase 1 decisions

- Core and accounts only. Web and PostgreSQL 17 only in Compose. Defer Redis, Celery, scheduler and Mailpit to Phase 6.
- Use AbstractUser with a canonical unique staff username and staff email for future recovery. Leave Django admin unmounted while MFA is pending in Phase 7.
- Published source revisions trigger translation staleness assessment. Unpublished edits leave public snapshots intact. Defer public stale-content and SEO policy to Phase 3.
- Audit orchestration must preserve dependency direction from presentation to domain.
- Approved provisional retention is 12 months for quotes and 90 days each for chats and photos. The 30-day backup expiration remains proposed. Destructive production retention requires business and privacy approval.
- For Phase 5, the proposed file cap is 5,000,000 bytes per photo and ten photos. The aggregate cap remains pending.

### Phase 1.1 decisions

- Package the PostgreSQL 17 hook in the image as root-owned mode 0644 and use the official entrypoint's sourcing path. Validate required inputs before SQL and transfer passwords to psql through its environment.
- Set the bootstrap identity and database explicitly to postgres. Keep application and test role privileges separate and retain the application-authenticated health check.
- Verify with a unique Compose project and Docker-assigned loopback ports. Preserve the existing partially initialized volume for a separate owner decision.

### Phase 1.2 decisions

- Keep application files root-owned and run tooling as the existing non-root user. Place pytest and Ruff caches in separate subdirectories of an owner-only directory under /tmp, configured in the image.
- Attach the regular development project to postgres_data_v2 and preserve the original and Phase 1.1 verification volumes.

## Cinematic verification correction

The automatic introduction and scroll timeline share the renderer but use separate clocks. The neighbouring house exits laterally during the daylight transition. The headline remains visible longer and the stage checks live viewport bounds before drawing. Local evidence is excluded from Git and Docker build contexts.

On December 27, 2026, the owner accepted milestones A–D for the client demo after all 12 checks passed. Production performance verification remains open.
