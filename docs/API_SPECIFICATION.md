# Proposed API inventory

Prefix JSON endpoints with /api/v1/. Public HTML handles public content, quote forms and staff dashboard pages. Same-origin unsafe methods require CSRF, including anonymous session-bound workflows. Staff operations require a fresh authorized session with MFA and action-specific permission.

| Method and route | Access | Request and success |
|---|---|---|
| GET /api/v1/addresses/suggestions/ | Anonymous session | Query text, optional provider session token. 200 with labeled suggestions and opaque IDs, or empty list when disabled. |
| POST /api/v1/chat/conversations/ | Anonymous session | Locale and notice acknowledgment. 201 with opaque conversation ID and expiry. |
| POST /api/v1/chat/conversations/{id}/messages/ | Owning session | Message text. 200 with sanitized reply, available quote action and fallback indicator. |
| POST /api/v1/chat/conversations/{id}/quote/ | Owning session | Same quote payload and explicit confirmation. 201 with reference and localized confirmation. |
| GET /api/v1/staff/integrations/ | Staff | 200 with enabled/disabled/degraded states, without credentials or raw provider errors. |

Quote fields are full_name, phone, email and moving_date (ISO date), optional pickup_address, dropoff_address, moving_details and up to 10 JPEG/PNG/WebP photos with a cap of 5,000,000 bytes each and 50,000,000 bytes combined. The multipart request limit is 51,000,000 bytes. Validate server-side, normalize contact fields, enforce Vancouver date rules, and verify images by decode. Exact retries replay the prior result, conflicting reuse returns 409. No public lookup by quote reference.

Use a consistent error envelope with code, localized message, field errors and request ID. Use 400 for invalid input, 403 for denied access or CSRF, 404 for inaccessible session-bound IDs, 409 for conflicting idempotency, 413 for oversized requests, 415 for unsupported request media, 429 with Retry-After, and 503 for temporary unavailability with no saved submission. Suggested initial limits subject to traffic testing are 5 quote attempts per 15 minutes per session and 20 per IP, 30 address lookups per minute per session, and 10 chat messages per minute per session with an IP backstop and provider budget. Avoid forcing an address lookup for submission. Staff HTML lists paginate with a default of 25, stable creation date and ID ordering. Document finalized JSON contracts in OpenAPI when implemented.

Keep the website form and structured chatbot submission on one quote service. Defer a general-purpose quote REST endpoint until a concrete consumer is identified.

## Phase 5 HTML contract

The existing localized quote routes and legacy POST use the same Django service. A GET supplies a signed submission token bound to an HttpOnly browser-session scope cookie. Send the token and CSRF value with the form. Local photos use repeated multipart photos fields. The external demo accepts URL-encoded fields only. Validation retains entered data, with a reselection notice for files. A successful request redirects to the session confirmation. A conflicting or expired token returns 409 and a fresh form key. Invalid photos return 400, large requests 413, unsupported multipart profiles 415, rate limiting 429 and storage or database failures 503.

Local staff may GET /staff/<reference>/photos/<photo_id>/ using the internal quote UUID and attachment UUID. Both must match. No general quote API or public file URL is added.
