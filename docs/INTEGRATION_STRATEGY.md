# Integration strategy

| Capability | Local and test behavior | Production activation and fallback |
|---|---|---|
| AI chat, writing and translation | Deterministic provider fixtures | Feature-specific enablement and validated credentials, models, timeout, limits and budget. Approved knowledge only. Degrade to contact/quote options. Articles and translations remain drafts. |
| Google Places | Deterministic suggestions | Enable after credentials, billing and terms review. Preserve editable manual address fields. |
| Google reviews | Fixtures in test and an empty public state | Verify Business Profile, provider availability, quotas, price, coverage and display terms. Label filtered selection, include attribution and source links. Keep empty state until approved. |
| Email | Mailpit locally, in-memory tests | Configure verified sender and approved provider. Surface outbox failures and retry from dashboard. |
| Storage | Separate local private and public namespaces | Select provider and test authorization, deletion, recovery and backup behavior before activation. |
| Analytics/Search Console | Off | Verify ownership and enable only approved privacy-conscious events after consent review. |

Keep secrets server-side. Validate enabled providers at startup or through explicit readiness checks. Fail production configuration for mock provider modes likely to mislead users. Use provider-scoped timeouts, bounded retries and deterministic failure tests. Chat tools have no direct permission to write quotes. A structured browser action and explicit confirmation invoke the application service.

Google Places review coverage and Business Profile API access must be verified before depending on eligible five-star results. If the authorized source cannot support the requested experience, propose keeping the empty state or linking to the verified profile for owner approval.

- [Google Places display policies](https://developers.google.com/maps/documentation/places/web-service/policies)

## Phase 5 boundaries

Manual address fields remain independent of provider credentials. Future Places suggestions must preserve manual input and require explicit activation. Phase 6 can consume pending customer and staff intents by quote ID and kind. Recipient resolution, retries and dispatch remain separate. No live integrations are active.
