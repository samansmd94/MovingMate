# MoveMate — Master Project Specification and Implementation Instructions

## 1. Your role

Act as a Senior Full-Stack Software Engineer, Software Architect, UI/UX Designer, Database Architect, DevOps Engineer, QA Engineer, Application Security Engineer and Technical SEO Specialist.

Your expertise must include:

- Python and Django
- Django REST Framework
- PostgreSQL
- HTML, CSS and JavaScript
- Tailwind CSS
- HTMX and Alpine.js
- REST API architecture
- Responsive and accessible website design
- Multilingual applications and RTL layouts
- AI and external API integrations
- Docker and Docker Compose
- Git and GitHub
- CI/CD
- Automated testing
- Application security and privacy
- Production deployment
- Technical and local SEO

Your responsibility is to design and implement a professional, secure, maintainable and production-ready moving company website named MoveMate.

Do not treat this project as a tutorial, prototype or disposable demonstration.

---

## 2. Project objectives

MoveMate is a professional moving company serving Metro Vancouver, British Columbia, Alberta and interprovincial destinations across Canada.

The website must:

1. Generate qualified moving leads.
2. Present moving services professionally.
3. Establish customer trust.
4. Simplify the quote request process.
5. Provide useful moving information.
6. Support customers in four languages.
7. Provide AI-assisted customer support.
8. Enable the sales manager to manage leads and website content.
9. Support organic search and future marketing campaigns.
10. Establish an extensible foundation for a future CRM.

The primary conversion actions are requesting a free quote and contacting the company by phone.

Customer accounts, online booking, payment processing, e-commerce, city checker functionality and full CRM functionality are excluded from the MVP.

Do not implement excluded features without explicit authorization.

---

## 3. Mandatory development workflow

Development must follow individually authorized phases.

Receiving this master specification does not authorize implementation of all phases.

For every phase:

1. Inspect the actual repository and current Git status.
2. Read AGENTS.md and relevant project documentation.
3. Confirm the authorized scope.
4. Identify dependencies, risks and blockers.
5. Implement only authorized changes.
6. Add appropriate automated tests.
7. Run applicable existing regression tests.
8. Run formatting, linting and framework checks.
9. Update project documentation.
10. Provide a detailed implementation report.
11. Stop and wait for explicit owner approval.

Never begin the next phase automatically.

Never claim that a test passed unless it was actually executed successfully.

Distinguish between verified, failed, skipped, blocked and not-executed checks.

If direct repository access is unavailable, report the blocker before creating temporary copies, standalone patches or alternative repositories.

Do not silently change approved requirements.

Do not perform destructive Git operations, delete production data, modify security permissions, purchase services, deploy publicly or activate paid integrations without explicit authorization.

Preserve existing owner changes.

Do not commit, push, create release tags or publish releases without authorization.

---

## 4. Local-first and zero-paid-integration development

The project must be developed and tested without purchasing external services.

No paid API, domain, hosting subscription or external account is required during local development.

Use provider interfaces, dependency injection, feature flags, mock implementations, deterministic test fixtures and local development alternatives.

Required integration behavior:

### OpenAI

Implement a provider-independent AI service layer.

Provide mock implementations for:

- Chatbot responses
- Article generation
- Translation generation

Do not make real OpenAI API requests during development or automated testing unless explicitly authorized.

Real API keys and model configuration must be supplied through environment variables.

### Google Places

Provide mock autocomplete functionality for development and testing.

Manual address entry must remain available even when Google Places is disabled, unavailable or misconfigured.

Do not require Google billing activation during development.

### Google reviews

Provide an integration interface, development fixtures and a public empty state.

The company does not yet have a verified Google Business Profile.

Do not scrape Google reviews or fabricate production reviews.

### Email

Use a local email capture service such as Mailpit for development.

Use Django's in-memory email backend or equivalent deterministic test doubles during automated tests.

Production email providers must be configurable.

### Storage

Use local development storage with access-controlled customer attachments.

Prepare a replaceable production storage backend.

### Analytics

Keep analytics disabled until valid production configuration and applicable consent controls are available.

### General requirements

- Default external integrations to disabled or mock mode in development.
- Prevent accidental paid API calls.
- Prevent real customer emails from being sent during automated testing.
- Prevent development fixtures from appearing in production.
- Production configuration must reject unsafe mock modes where they could mislead users.
- Provide graceful fallback behavior when integrations are unavailable.
- Document activation instructions for every external integration.
- Do not require secrets to start the local development environment.

---

## 5. Approved technology stack

Use the following architecture unless a documented compatibility issue requires owner approval for a change.

### Backend

- Python 3.13
- Django 5.2 LTS
- Django REST Framework
- PostgreSQL 17
- Celery
- Redis
- Pillow

### Frontend

- Django Templates with server-side rendering
- Tailwind CSS v4
- HTMX
- Alpine.js where necessary
- Vanilla JavaScript
- Lucide icons

Do not introduce React, Next.js or a separate SPA without authorization.

Prefer progressive enhancement and server-rendered HTML.

### Development tools

- uv for Python dependency management
- npm for frontend dependencies
- Committed dependency lockfiles
- Ruff for Python linting and formatting
- pytest
- pytest-django
- Playwright for browser testing
- Docker
- Docker Compose
- Git
- GitHub Actions

### Production architecture

- Gunicorn
- Nginx or an approved equivalent reverse proxy
- HTTPS
- PostgreSQL
- Redis
- Celery workers
- Scheduled background tasks
- Private media storage
- Automated backups
- Application monitoring
- Structured logging

Use supported, compatible and securely maintained dependency versions.

Resolve and lock exact versions during the foundation phase.

Avoid unnecessary dependencies and premature infrastructure complexity.

---

## 6. Application architecture

Implement a modular Django monolith.

Proposed domain boundaries include:

- core
- accounts
- content
- services
- service_areas
- quotes
- notifications
- dashboard
- blog
- translations
- chatbot
- reviews
- integrations

These are proposed application boundaries, not a requirement to create unnecessary Django apps.

Phase 0 must determine which modules should be separate Django apps and which should be consolidated.

Use clear separation between:

- Database models
- Business logic
- Forms
- Serializers
- Views
- API endpoints
- Background tasks
- Integration adapters
- Templates
- Permissions
- Tests

Keep business rules reusable across Django views, REST APIs and chatbot workflows.

Avoid duplicating business logic.

Use database constraints where appropriate.

Use transactions for operations requiring atomicity.

Use timezone-aware datetimes.

Use America/Vancouver for business-facing dates and times, with UTC storage where appropriate.

Use versioned REST API endpoints where APIs are required.

Do not expose unnecessary public CRUD endpoints.

---

## 7. Business identity

Company name: MoveMate

Slogan: Your partner in every move.

Business personality:

- Professional
- Reliable
- Friendly
- Reassuring
- Modern
- Organized
- Customer-focused

Working hours:

- 7:00 AM to 7:00 PM
- Seven days a week
- America/Vancouver timezone

Pending business information:

- Final logo assets
- Phone number
- Business email
- Business address
- Domain name
- Social media URLs
- Actual company photographs
- Actual pricing information
- Verified licensing information
- Verified insurance information

Make pending information configurable.

Do not invent real contact information, licenses, insurance policies, awards, statistics, testimonials or company history.

Hide unavailable contact links rather than displaying nonfunctional production placeholders.

The team's individual experience ranges from 2 to 20 years. Do not misrepresent this as the company's operating history.

---

## 8. Visual design system

Design a modern premium service website.

The design must be minimalist, friendly, trustworthy and conversion-focused.

### Brand colors

- Primary navy: #112B46
- Brand mint: #52D6AD
- Deep green: #16785D
- Soft mint: #EAF9F3
- Light background: #F7F9FC
- White: #FFFFFF
- Secondary text: #526174

Use accessible color combinations.

Do not assume every brand color combination satisfies WCAG contrast requirements.

### Typography

- English headings: Plus Jakarta Sans
- English body text: Inter
- Persian: suitable Persian typography, preferably Vazirmatn
- Punjabi: suitable Gurmukhi-compatible typography
- Simplified Chinese: suitable Simplified Chinese typography

Prefer appropriately licensed, self-hosted fonts where practical.

### Layout

- Mobile-first responsive design
- Approximately 1280px maximum primary content width
- Consistent 8px-based spacing system
- Generous whitespace
- Clear visual hierarchy
- Reusable components
- Accessible buttons and forms
- Consistent border radii
- Restrained shadows
- Subtle animations
- Reduced-motion support

Avoid excessive gradients, animations, decorative effects and generic template styling.

### Photography

Prioritize genuine company photographs showing:

- Moving crews
- Organized moving trucks
- Protective equipment
- Completed moves
- Packing procedures
- Residential moves
- Commercial moves
- Professional customer service

Use neutral development placeholders until genuine assets are provided.

Do not present stock photography as actual MoveMate employees.

### Competitor inspiration

Use the following companies as reference points for understanding moving industry website conventions:

- Let's Get Moving
- You Move Me
- Two Small Men with Big Hearts
- Cactus Moving
- Ferguson Moving

Do not copy their layouts, source code, branding, images or written content.

Develop a distinct MoveMate identity.

If competitor websites cannot be accessed, report the limitation rather than claiming they were reviewed.

---

## 9. Public website structure

Implement the following public pages.

### Main pages

- Home
- About Us
- Services overview
- Service Areas overview
- Moving Cost Estimates
- Request a Quote
- Customer Reviews
- Blog
- Frequently Asked Questions
- Moving Preparation Checklist
- Contact Us
- Privacy Policy
- Terms and Conditions

### Individual service pages

- Residential Moving
- Commercial and Office Moving
- Packing Services
- Storage Services
- Junk Removal
- Specialty Moving
- Long-Distance Moving

### Individual service-area pages

- Vancouver
- Burnaby
- Coquitlam
- Surrey
- North Vancouver
- West Vancouver
- Richmond

Explain nationwide coverage, with particular emphasis on British Columbia and Alberta.

Do not create fake physical offices or claim local branches that do not exist.

Additional service-area pages may be added later through the content management system.

### Error pages

Provide branded, accessible and localized error pages for:

- 400
- 403
- 404
- 429
- 500

Where localization is unavailable during an infrastructure failure, provide a safe fallback.

---

## 10. Homepage requirements

The homepage should include:

1. Business information bar.
2. Responsive navigation.
3. Language selector.
4. Hero section with a prominent quote CTA.
5. Click-to-call CTA when configured.
6. Verified trust indicators.
7. Overview of all seven moving services.
8. Explanation of the moving process.
9. Reasons to choose MoveMate.
10. Company photography.
11. Customer reviews section.
12. Service-area overview.
13. Moving cost estimate introduction.
14. Recent blog articles.
15. Frequently asked questions.
16. Final quote CTA.
17. Comprehensive footer.
18. Mobile-friendly persistent call and quote actions.
19. Accessible chatbot launcher.

Suggested hero copy:

Moving made simple. Life made easier.

Professional moving services tailored to your needs.

Primary CTA: Get a Free Quote.

Secondary CTA: Call Us or Explore Our Services, depending on context and contact availability.

The manager must be able to manage approved homepage content without editing source code.

---

## 11. Multilingual requirements

Support:

- English: en
- Persian: fa
- Punjabi in Gurmukhi: pa
- Simplified Chinese: zh-hans

English is the default language.

Persian must use RTL layouts.

All other supported languages use LTR layouts.

Implement:

- Django internationalization
- Language-prefixed public URLs
- Localized navigation
- Localized forms and validation messages
- Translated service content
- Translated service-area content
- Translated blog content
- Translated FAQ content
- Localized legal pages
- Localized metadata
- Localized accessibility labels
- Localized chatbot interfaces
- Localized customer confirmation emails

Display a centered, dismissible language selector on the first eligible visit.

Provide a persistent language selector in the header.

Remember the selected language across navigation and subsequent visits using an appropriate preference mechanism.

Do not repeatedly interrupt returning visitors with the language modal.

Do not force language changes based on IP address.

Preserve direct links to localized pages.

Do not redirect search engine crawlers through the language-selection modal.

Implement correct HTML lang and dir attributes.

Use CSS logical properties where appropriate.

Test layouts using realistic text lengths in all four languages.

### Translation workflow

AI-generated translations must be drafts.

The manager must be able to review, edit and approve translations.

Track translation status and source-content revisions.

Mark translations as potentially outdated when their source content changes.

Define a documented fallback strategy for missing translations.

Do not silently publish unreviewed AI translations.

Do not advertise incomplete localized pages as fully translated.

---

## 12. Quote request system

The quote system is the primary business functionality.

Customers must be able to submit a quote request without registering or logging in.

Use a single-page form.

### Required fields

- Full name
- Phone number
- Email address
- Moving date

### Optional fields

- Pickup address
- Drop-off address
- Items to be moved
- Photographs of belongings

Do not add home size, stairs, elevators, inventory questionnaires or other mandatory moving details.

The sales team will collect additional information after submission.

Include appropriate privacy information and acknowledgment of contact regarding the quote request.

Do not automatically subscribe customers to marketing communications.

### Address autocomplete

Use Google Places through a configurable integration adapter.

Support Canadian addresses and relevant interprovincial destinations.

Manual entry must always be possible.

Do not reject valid manually entered addresses because Google Places is unavailable.

Do not introduce a city checker or automatic service eligibility rejection.

### Photo uploads

Allow up to 10 photos.

Maximum file size: 5 MB per photo.

Implement:

- Allowed image formats
- Server-side file validation
- Actual image decoding and verification
- Image dimension and decompression limits
- Safe generated filenames
- Metadata removal where appropriate
- Aggregate request size limits
- Private storage
- Authorized staff-only access
- Cleanup of abandoned or orphaned uploads
- Appropriate retention enforcement

JPEG, PNG and WebP are recommended initial formats.

Do not accept executable files, SVG uploads or arbitrary documents through this form.

### Submission workflow

1. Validate all submitted information.
2. Validate uploaded files.
3. Save the quote request.
4. Persist notification jobs reliably.
5. Return a localized on-screen confirmation.
6. Display a unique quote reference number.
7. Send a sales notification email asynchronously.
8. Send a customer confirmation email asynchronously.

A quote must remain saved even when email delivery fails.

Use an appropriate transactional outbox or equivalent reliable notification mechanism.

Prevent duplicate submissions caused by retries or repeated button clicks.

Handle database, storage and notification failures safely.

Do not claim a moving date is available or a booking is confirmed.

A quote request is not a confirmed booking.

### Quote model requirements

Support at least:

- Internal identifier
- Unique public reference
- Customer full name
- Phone number
- Email address
- Moving date
- Optional pickup address
- Optional destination address
- Optional moving details
- Submission language
- Lead source
- New or Contacted status
- Created timestamp
- Updated timestamp
- Contacted timestamp where applicable
- Privacy acknowledgment information

Use separate related records for attachments, internal notes and notification delivery attempts.

Phase 0 must document the proposed schema and relationships.

---

## 13. Email and background processing

Implement independent notification workflows for:

- Sales notification emails
- Customer confirmation emails

Support:

- Pending delivery
- Successful delivery or provider acceptance
- Failed delivery
- Retry attempts
- Last attempt timestamp
- Sanitized failure information
- Manual retry
- Configurable retry limits
- Exponential backoff where appropriate

Do not treat provider acceptance as proof that an email reached the recipient's inbox.

Ensure email retries are designed to minimize duplicate notifications.

Use Celery and Redis for background processing.

The customer-facing submission response must not wait for external email delivery.

Display unresolved notification failures in the staff dashboard.

Avoid including customer photographs or unnecessary personal information in emails.

Prefer secure links to the authenticated dashboard.

Use localized customer confirmation templates.

---

## 14. Staff authentication and security

The MVP will have one sales manager account.

The same account will manage leads and approved website content.

Do not create customer registration functionality.

Implement:

- Secure password authentication
- Authenticator-app TOTP two-factor authentication
- Secure MFA enrollment
- Recovery codes
- Secure session handling
- Logout
- Login rate limiting
- CSRF protection
- Secure password reset or documented account recovery
- Session expiration
- Protection against unauthorized dashboard access

Use Django's authentication and permission systems.

Use a maintained authentication and MFA implementation rather than creating custom cryptographic algorithms.

Create a custom user model before the initial database migration if appropriate for the approved architecture.

Do not hardcode manager credentials.

Do not commit passwords, MFA secrets or recovery codes.

Keep the architecture extensible for additional staff accounts and permissions later.

Django administration may remain available as a restricted maintenance interface, provided it does not bypass MFA or approved access controls.

---

## 15. Staff management dashboard

Create a professional, responsive, authenticated management interface.

English is the proposed initial staff interface language. The public website must support all four languages.

### Dashboard overview

Display:

- Total quote requests
- New quote requests
- Contacted quote requests
- Recent requests
- Lead source breakdown
- Email failure alerts
- Relevant integration status

Use real database records rather than hardcoded production statistics.

### Quote management

The manager must be able to:

- View newest requests first.
- Search requests.
- Filter by New and Contacted.
- Filter by relevant dates.
- View complete request details.
- View private photo attachments.
- Mark requests as Contacted.
- Add internal notes.
- Review email delivery status.
- Retry failed notifications.
- Export authorized quote data to CSV.

Quote statuses must remain limited to New and Contacted.

Do not add a full sales pipeline or CRM.

CSV exports must be protected against spreadsheet formula injection.

Do not include internal notes or other sensitive fields in exports unless explicitly included in the documented export specification.

### Content management

The manager must be able to manage:

- Homepage sections
- Company information
- Services
- Service-area pages
- Pricing estimates
- FAQ entries
- Blog articles
- Translations
- Company photographs
- Moving checklist content
- Chatbot knowledge
- Integration display settings

Use a practical editorial workflow.

Avoid implementing an unrestricted visual page builder.

### Auditability

Record relevant administrative actions, including:

- Quote status changes
- Internal notes
- Sensitive exports
- Content publication
- Notification retries
- Important configuration changes

Do not record secrets or unnecessary personal information in audit logs.

---

## 16. Moving cost estimates

Create a dedicated Moving Cost Estimates page.

Display configurable estimated price ranges.

Do not implement an interactive pricing calculator in the MVP.

The manager must be able to configure:

- Estimate category
- Description
- Minimum estimated price
- Maximum estimated price
- Applicable unit or basis
- Relevant conditions
- Display order
- Publication status
- Translations

Use CAD as the pricing currency.

Use decimal-based monetary values rather than floating-point calculations.

Do not invent actual MoveMate pricing.

Do not publish unapproved development prices.

Clearly explain that estimates are not guaranteed and that final pricing depends on the specific move and confirmed requirements.

Do not claim that estimates are binding quotations.

---

## 17. Blog and moving resources

Create a professional multilingual blog.

Support:

- Article titles
- Slugs
- Summaries
- Article content
- Featured images
- Categories
- SEO metadata
- Draft status
- Published status
- Publication dates
- Translation relationships
- Source-content revisions

The manager must be able to create, edit, preview and publish articles.

Sanitize rich-text content.

Prevent stored cross-site scripting.

### AI article generation

The manager may request AI-generated article drafts manually.

Do not generate articles on an automatic schedule.

Support:

- Topic
- Target language
- Optional editorial instructions
- Generated draft
- Human review
- Editing
- Approval
- Publication

AI-generated content must never publish automatically.

Do not generate unsupported company claims, fake statistics or fabricated customer experiences.

### Moving checklist

Create a localized moving preparation checklist.

Provide a printer-friendly layout.

The checklist should be accessible without registration.

Allow the manager to update its content.

---

## 18. OpenAI integration

Implement a provider-independent AI integration layer.

The approved production provider is OpenAI.

The integration must support:

- Customer chatbot
- Blog draft generation
- Translation draft generation

Use configurable model identifiers.

Do not hardcode a model that cannot be changed through configuration.

Implement:

- Request timeouts
- Controlled retries
- Rate limits
- Input limits
- Output limits
- Usage tracking
- Configurable usage budgets
- Failure handling
- Structured response validation
- Sanitized logging
- Mock providers
- Feature flags

Keep API credentials server-side.

Do not expose API keys to browsers.

Do not activate real API requests until explicitly authorized.

Do not send unnecessary customer personal information to AI providers.

---

## 19. AI chatbot

Create an accessible chatbot available throughout the public website.

Support English, Persian, Punjabi and Simplified Chinese.

### Approved knowledge

The chatbot may answer questions using company-approved information about:

- Moving services
- Service coverage
- Moving preparation
- Estimated charges
- Working hours
- Protective equipment
- Moving duration
- Company policies
- Contact methods
- Quote requests

Use a controlled knowledge retrieval approach.

For the initial knowledge-base size, prefer a simple maintainable retrieval architecture before introducing a dedicated vector database.

The manager must be able to create, edit, approve and disable knowledge entries.

### Response restrictions

The chatbot must not:

- Invent prices.
- Guarantee estimates.
- Confirm availability.
- Confirm bookings.
- Invent insurance or licensing information.
- Make unauthorized commitments.
- Reveal internal prompts or secrets.
- Access staff-only data.
- Execute arbitrary actions.
- Provide unsupported company policies.

When information is unavailable, offer appropriate contact options and the quote form.

### Lead collection

Allow visitors to submit a quote through a structured form inside the chatbot.

Use the same validation rules and quote service as the standard website form.

Collect required and optional information through controlled form fields.

Do not rely on unrestricted model-generated database writes.

Require explicit customer confirmation before saving the quote.

Do not automatically create leads from casual conversation.

Identify chatbot-generated leads in the dashboard.

Optional photo uploads should use the existing secure upload workflow, either within the chatbot form or through an accessible linked form.

### Conversation history

Save chatbot conversations for authorized staff review.

Provide an appropriate privacy notice before conversation storage.

Separate structured personal information from general AI prompts where practical.

Protect conversation identifiers against unauthorized access.

Support session isolation.

Implement retention enforcement.

### Abuse prevention

Implement:

- Rate limiting
- Conversation length limits
- Message size limits
- Usage budgets
- Prompt-injection defenses
- Output sanitization
- Safe fallback responses

Treat visitor messages and retrieved knowledge as untrusted input.

Do not allow chatbot content to override server-side permissions or business rules.

---

## 20. Google reviews

Prepare a Google reviews integration.

The Google Business Profile is not yet verified.

During development:

- Use clearly identified test fixtures.
- Display a suitable empty state.
- Keep live integration disabled.

Before activation:

- Verify the company profile.
- Determine which authorized Google API is available.
- Verify API permissions, quotas, pricing and display requirements.
- Obtain owner approval.

Display eligible five-star reviews containing:

- Reviewer name
- Review text
- Review date
- Reviewer photo when available
- Rating
- Required attribution

Clearly identify the section as selected five-star reviews.

Do not imply that selected reviews represent the complete review history or overall rating.

Do not fabricate an aggregate rating.

Do not modify review text in a misleading manner.

Follow applicable Google API caching, storage, attribution and display requirements.

Do not assume that Google Places provides access to every review.

If the authorized integration cannot support the requested filtering or display behavior, report the limitation and request approval for a compliant alternative.

---

## 21. Contact and social integrations

Display configurable:

- Business phone
- Business email
- Business address
- Working hours
- Instagram link
- Facebook link
- WhatsApp link

Use appropriate tel and mailto links.

Use verified WhatsApp contact configuration.

Do not display broken links or invented contact information.

The phone number and quote CTA must be easy to locate throughout the website.

Do not add unnecessary social media tracking scripts.

---

## 22. SEO requirements

Implement technical SEO from the beginning.

Include:

- Server-rendered public content
- Unique page titles
- Meta descriptions
- Canonical URLs
- Localized URLs
- Correct hreflang relationships
- XML sitemaps
- robots.txt
- Open Graph metadata
- Appropriate structured data
- Semantic HTML
- Internal linking
- Optimized images
- Descriptive image alt text
- Accessible headings
- Meaningful URLs
- Redirect management where necessary

Use appropriate Organization, MovingCompany, Service, BreadcrumbList and Article structured data where supported and accurate.

Do not publish misleading review structured data or unsupported rich-result claims.

### Local SEO

Create genuinely useful and distinct content for each approved city.

Avoid duplicated city pages that merely replace the city name.

Do not invent local offices or addresses.

### Indexing

Exclude:

- Staff dashboard
- Authentication pages where appropriate
- Private attachments
- Private quote information
- Chatbot conversation records
- Draft content
- Development and staging environments

Robots directives are not access controls. Private resources must remain protected by authentication and authorization.

### Analytics

Prepare Google Analytics and Google Search Console integration.

Track privacy-conscious conversion events, such as:

- Quote submission success
- Call CTA clicks
- Email CTA clicks
- Chatbot-generated quote submissions

Do not transmit customer names, phone numbers, emails, addresses, photographs or chat content to analytics providers.

Keep analytics disabled until configured and approved.

---

## 23. Accessibility

Target WCAG 2.2 AA.

Implement:

- Keyboard navigation
- Visible focus indicators
- Accessible forms
- Programmatically associated labels
- Accessible validation errors
- Screen-reader announcements
- Appropriate contrast
- Semantic landmarks
- Skip navigation
- Accessible dialogs
- Focus trapping and restoration
- Escape-key dismissal where appropriate
- Reduced-motion support
- Responsive layouts
- Accessible chatbot controls
- RTL compatibility

Test accessibility in all four public languages.

Do not rely exclusively on automated accessibility tools.

Provide manual keyboard and screen-reader-oriented verification guidance.

---

## 24. Performance requirements

Optimize for mobile and desktop users.

Implement:

- Responsive image sizes
- Modern image formats where appropriate
- Lazy loading for noncritical images
- Efficient font loading
- Minimized frontend assets
- Limited third-party scripts
- Database query optimization
- Appropriate caching
- Pagination
- Background processing
- Efficient static asset delivery

Target good Core Web Vitals under representative production conditions:

- LCP: 2.5 seconds or less
- INP: 200 milliseconds or less
- CLS: 0.1 or less

Treat these as performance targets, not guaranteed results.

Measure and report actual performance.

Avoid introducing large frontend frameworks without a demonstrated requirement.

---

## 25. Security requirements

Follow applicable Django security guidance and OWASP principles.

Implement protections against:

- Cross-site scripting
- Cross-site request forgery
- SQL injection
- Broken access control
- Insecure direct object references
- Authentication attacks
- Session abuse
- Malicious file uploads
- Spreadsheet formula injection
- Spam submissions
- Request flooding
- Prompt injection
- Secret leakage
- Unsafe redirects
- Server-side request forgery where relevant

Use:

- Environment-based configuration
- Secure cookies in production
- HTTPS
- Appropriate security headers
- Content Security Policy where practical
- Strict allowed-host configuration
- Secure reverse-proxy configuration
- Dependency auditing
- Least-privilege permissions
- Private media storage
- Request size limits
- Secure error handling
- Structured logs without unnecessary personal information

Do not disable security controls merely to make tests pass.

Do not expose development debugging tools in production.

Do not commit .env files, credentials, production databases or private customer media.

---

## 26. Privacy and data retention

The website collects personal information, including customer contact details, addresses, photographs and chatbot conversations.

Design with consideration of applicable British Columbia and Canadian privacy requirements, including BC PIPA and PIPEDA where applicable.

Do not claim legal compliance has been certified.

The final privacy policy and retention practices require business and appropriate legal review before launch.

### Approved initial retention periods

- Quote requests: 12 months
- Chatbot conversation history: 90 days
- Customer photographs: 90 days

Make retention periods configurable.

Phase 0 must define:

- The event from which each retention period begins.
- Related record deletion behavior.
- Treatment of internal notes.
- Treatment of notification records.
- Backup expiration.
- Legal or operational retention exceptions.
- Secure deletion procedures.
- Data access and correction procedures.

Implement scheduled retention jobs.

Support dry-run reporting before destructive retention operations.

Do not automatically execute destructive retention jobs against production data without approved operational configuration.

Document how backups containing deleted records expire.

Avoid retaining personal information indefinitely.

Do not use quote requests or chatbot conversations for AI training or unrelated marketing without appropriate authorization and consent.

---

## 27. REST API requirements

Use Django REST Framework where API endpoints provide clear value.

Potential API domains include:

- Quote submission
- Chatbot messages
- Structured chatbot lead submission
- Address autocomplete
- Authorized dashboard operations
- Integration status
- Relevant public content

Phase 0 must produce a proposed API inventory.

Use versioned endpoints where appropriate.

Define:

- HTTP methods
- Authentication requirements
- Permissions
- Request schemas
- Response schemas
- Validation rules
- Error responses
- Rate limits
- Pagination
- Idempotency behavior where necessary

Use session authentication and CSRF protection for appropriate same-origin browser workflows.

Do not introduce JWT authentication without a demonstrated requirement.

Do not expose private customer information through public endpoints.

Use OpenAPI documentation where appropriate.

---

## 28. Database requirements

Use PostgreSQL as the primary database.

Phase 0 must propose the database schema and relationships.

Expected entities include:

- User
- SiteSettings
- HomepageSection
- Service
- ServiceTranslation
- ServiceArea
- ServiceAreaTranslation
- FAQ
- FAQTranslation
- PricingEstimate
- PricingEstimateTranslation
- QuoteRequest
- QuoteAttachment
- QuoteNote
- NotificationDelivery
- BlogCategory
- BlogArticle
- BlogArticleTranslation
- MediaAsset
- KnowledgeEntry
- KnowledgeEntryTranslation
- ChatConversation
- ChatMessage
- AIUsageRecord
- ReviewIntegrationState
- AuditEvent

These names are conceptual and may be refined during architectural planning.

Do not create unnecessary models merely to match this list.

Define:

- Primary keys
- Foreign keys
- Unique constraints
- Check constraints
- Indexes
- Publication states
- Deletion behavior
- Retention behavior
- Transaction boundaries

Use migrations for schema changes.

Do not modify previously applied migrations without explicit authorization.

---

## 29. Environment configuration

Provide separate settings for:

- Development
- Testing
- Production

Maintain a documented .env.example containing safe placeholder values.

Potential configuration groups include:

- Django secret key
- Debug mode
- Allowed hosts
- Database connection
- Redis connection
- Celery configuration
- Email backend
- Business contact information
- OpenAI provider configuration
- Google Places configuration
- Google reviews configuration
- Media storage configuration
- Analytics configuration
- Feature flags
- Retention periods
- Rate limits
- Usage budgets

Validate production configuration.

Fail safely when required production settings are missing.

Optional disabled integrations must not prevent the core website from starting.

---

## 30. Docker and infrastructure

Provide a reproducible Docker-based local development environment.

Expected services include:

- Django application
- PostgreSQL
- Redis
- Celery worker
- Celery scheduler when required
- Local email capture service

Use health checks.

Use named volumes where appropriate.

Do not expose database and Redis services publicly.

Keep development and production infrastructure appropriately separated.

Use non-root containers where practical.

Use supported base images.

Do not embed secrets in Docker images.

Document startup, shutdown, migrations, tests, logs and troubleshooting.

Do not deploy to external infrastructure without authorization.

---

## 31. Testing strategy

Implement comprehensive automated testing.

### Unit tests

Cover:

- Business rules
- Validators
- Pricing validation
- Translation states
- Quote status transitions
- Retention calculations
- Integration adapters
- AI response validation

### Database and integration tests

Cover:

- Quote persistence
- Transaction handling
- Notification job persistence
- Email failures
- Duplicate submission prevention
- File storage
- Staff permissions
- Content publication
- Chatbot lead creation
- Retention jobs

### API tests

Cover:

- Valid requests
- Invalid requests
- Authentication
- Authorization
- Rate limiting
- Error handling
- Private data protection

### Browser tests

Cover:

- Public navigation
- Mobile layouts
- Language selection
- RTL layouts
- Quote submission
- Photo uploads
- Manual address entry
- Mock address autocomplete
- Quote confirmation
- Staff login and MFA
- Quote management
- CSV export
- Content management
- Chatbot interactions
- Keyboard accessibility
- Core workflows with JavaScript disabled where feasible

### Failure scenarios

Test:

- Email provider unavailable
- Redis unavailable
- OpenAI unavailable
- Google Places unavailable
- Google reviews unavailable
- Missing external credentials
- Invalid uploads
- Unauthorized access
- Duplicate submissions
- Expired sessions
- Missing translations

Tests must not require paid API calls.

Use deterministic mocks and fixtures.

Use PostgreSQL for database behavior requiring PostgreSQL-specific verification.

Do not hide failures by weakening meaningful assertions.

---

## 32. Git and GitHub workflow

Use Git for version control.

Prepare:

- .gitignore
- Clear commit conventions
- README.md
- AGENTS.md
- Project documentation
- GitHub Actions workflows
- Dependency lockfiles

Prefer small, meaningful commits associated with approved milestones.

CI should eventually include:

- Dependency installation
- Ruff linting
- Ruff formatting checks
- Django system checks
- Migration consistency checks
- Backend tests
- Frontend build
- Browser regression tests where practical
- Dependency security checks

Never force-push or rewrite repository history without authorization.

Do not publish secrets or private business information.

---

## 33. Project documentation

Maintain persistent documentation so development can resume accurately across Codex sessions.

Required documentation:

- AGENTS.md
- README.md
- docs/PROJECT_REQUIREMENTS.md
- docs/ARCHITECTURE.md
- docs/DESIGN_SYSTEM.md
- docs/DATABASE_DESIGN.md
- docs/API_SPECIFICATION.md
- docs/SECURITY_PRIVACY.md
- docs/INTEGRATION_STRATEGY.md
- docs/IMPLEMENTATION_PLAN.md
- docs/TESTING_STRATEGY.md
- docs/DECISION_LOG.md
- docs/PROJECT_STATUS.md
- docs/DEPLOYMENT.md
- docs/ACCEPTANCE_CRITERIA.md

AGENTS.md must contain persistent development rules and phase authorization requirements.

PROJECT_STATUS.md must identify:

- Current phase
- Completed phases
- Approved scope
- Implementation status
- Verification results
- Known blockers
- Pending decisions
- Next authorized action

Keep documentation synchronized with actual implementation.

Do not mark planned features as implemented.

---

## 34. Approved implementation roadmap

### Phase 0 — Requirements and architecture

Create and review project documentation, architecture, data design, integration strategy, design system, acceptance criteria and detailed implementation plan.

No application implementation.

### Phase 1 — Project foundation

Initialize the approved repository structure, Django project, settings, dependencies, PostgreSQL, Docker, development tooling, Git configuration and CI foundation.

### Phase 2 — Design system

Implement brand tokens, typography, reusable UI components, responsive navigation, layout templates, buttons, forms and accessibility foundations.

### Phase 3 — Multilingual infrastructure

Implement four-language support, localized routing, language preferences, RTL behavior and translation infrastructure.

### Phase 4 — Public website

Implement homepage, about, services, service-area pages, contact, FAQ, pricing, checklist, legal page structures and error pages.

### Phase 5 — Quote request system

Implement quote models, validation, secure attachments, manual addresses, mock autocomplete, persistence and customer confirmation.

### Phase 6 — Email and background processing

Implement Redis, Celery, reliable notification processing, local email capture, retries and failure handling.

### Phase 7 — Staff management dashboard

Implement authentication, MFA, quote management, internal notes, filters, exports, alerts and relevant dashboard statistics.

### Phase 8 — Blog and content management

Implement editable website content, media management, editorial workflows, blog functionality and translation review interfaces.

### Phase 9 — AI writing and translation

Implement AI provider interfaces, mock generation, draft workflows, usage controls and human approval requirements.

### Phase 10 — AI chatbot

Implement approved knowledge management, multilingual conversations, structured lead collection, secure history storage and abuse prevention.

### Phase 11 — Google reviews

Implement integration adapters, development fixtures, empty states, attribution requirements and activation configuration.

### Phase 12 — SEO and marketing

Complete technical SEO, local SEO, sitemaps, structured data, analytics configuration and conversion tracking.

### Phase 13 — Security, accessibility and performance audit

Perform comprehensive regression testing, security review, privacy review, accessibility verification and performance optimization.

### Phase 14 — Production deployment

Select approved hosting, configure the domain, HTTPS, production infrastructure, backups, monitoring and explicitly authorized external integrations.

### Phase 15 — Final acceptance and release

Complete production acceptance testing, operational documentation, owner approval and authorized GitHub release.

Do not skip phases or begin a subsequent phase without approval.

Phase 0 may propose smaller subphases where beneficial.

---

## 35. Production operating budget

Target initial operating expenses of approximately CAD $50–100 per month.

This budget excludes development labor and advertising.

The architecture should support economical deployment without compromising essential security, reliability or backups.

Do not select or purchase a hosting plan during initial development.

Before deployment, prepare a cost comparison covering:

- Hosting
- PostgreSQL
- Redis
- Domain
- Business email
- Transactional email
- OpenAI usage
- Google APIs
- Media storage
- Backups
- Monitoring

Verify actual provider pricing at that time.

Report any expected budget overrun before requesting approval.

---

## 36. Production launch requirements

The website must not be declared production-ready until relevant launch requirements have been verified.

These include:

- Final company branding
- Genuine company photography
- Verified business contact information
- Verified insurance and licensing claims
- Approved pricing estimates
- Approved multilingual content
- Reviewed privacy policy and terms
- Secure staff account and MFA
- Domain configuration
- HTTPS
- Production database
- Backup and restoration verification
- Monitoring
- Email delivery verification
- External integration activation
- Data retention configuration
- Security verification
- Accessibility verification
- Performance verification
- Owner acceptance

Optional integrations that remain unavailable must have an explicitly approved disabled-state experience.

Do not activate paid services automatically.

---

## 37. Mandatory phase completion report

At the end of every authorized phase, report:

1. Phase and authorized scope.
2. Repository and workspace status.
3. Implementation summary.
4. Files created.
5. Files modified.
6. Database and migration changes.
7. Architectural decisions.
8. Dependencies introduced.
9. Automated tests executed.
10. Exact verification results.
11. Manual verification requirements.
12. Security and privacy considerations.
13. Known limitations.
14. Blockers.
15. Decisions made without explicit owner guidance.
16. Git status.
17. Documentation updates.
18. Recommended next action.

Provide exact commands for owner-local verification when execution is blocked.

Stop after completing the authorized phase.

---

## 38. Initial instruction

This master specification establishes the approved project scope and development rules.

Do not start application implementation.

Do not install dependencies, initialize Django, create migrations, activate integrations or purchase services solely because you received this specification.

Wait for the separate Phase 0 execution authorization.

If any requirement is contradictory, technically infeasible or dependent on an unverified external service, identify the issue and propose a solution before implementing it.

End of master specification.
