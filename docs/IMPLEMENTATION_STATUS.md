# Implementation status — 2 December 2026

This is the first working foundation for the complete blueprint. The original blueprint remains the target; not every production requirement has been implemented.

| Area | Working now | Next work |
| --- | --- | --- |
| Institution/identity | School selection and registration, five role sign-ins, sessions, CSRF, password hashing, school-scoped reads/writes | Institution approval, MFA/reset/invite flows, lifecycle, rate limiting, granular role grants |
| Membership | One classroom per teacher; one student link per parent/student; multiple accounts | Multi-class subject assignments, multiple children, role switching inside session, staff provisioning UI |
| Academics/people | Classes, students, current placement, timetable and simple overlap validation | Years/terms/electives, enrollment history, effective dates, substitution, import preview, promotion/rollover |
| Attendance | Period roster, bulk/individual marks, saved history and family view | Draft/submit locks, correction approvals, optimistic concurrency, configurable denominator, absence alerts |
| Learning/files | Materials, notes/links/files, assignment submit/resubmit, grading/feedback, late label | Immutable submission versions, scheduled publication, policy extensions, malware scan and quotas |
| Quizzes | Single-choice builder, server start/expiry, autosave, resume, automatic scores | Availability windows, question revisions, manual types, attempt policies/accommodations, ordered save revision checks |
| Results | Mark entry, submission/review/return/approval/publication and print | Versioned grading/rounding policy, absent/exempt handling, board templates, amendments, immutable reports |
| Finance | Charges, manual collections, exact decimals, unique references, balances and receipts | Fee plans, discounts, immutable ledger adjustments, refunds, allocation locking, gateway/webhooks/reconciliation |
| Transport | Bus assignments, trip start/end, browser GPS, freshness status, external map link | Explicit driver FK, route stop model, trip overlap constraints, historical points, sequence validation, tile provider, field testing |
| Hostel | Bed assignments, leave/movement state sequence, complaints | Dedicated warden grants, hostel roll call, mess/menu, effective history, fee integration, guardian acknowledgement |
| Notices/reports | School/class notices, CSV exports and audit log | Approval/schedules, per-user read/acknowledgement, outbox, email/SMS, large export jobs, richer reports |
| Infrastructure | Reproducible local startup, SQLite, migrations, bundled frontend | PostgreSQL/RLS, backups/restore, hosting, monitoring, production tests, accessibility audit, load/concurrency tests |

Basic access checks are present. Production security and concurrency hardening remain unverified. This build must use fictional/local review data until those gates are completed. No online payment, simulated GPS or invented live status is presented as real.

Implementation note: React + TypeScript and Django follow the blueprint. SQLite replaces PostgreSQL for easy local startup only. Redis/Celery/object storage are deferred until the core workflows and hosting are agreed. Backend views currently use Django JSON endpoints rather than DRF; OpenAPI/schema formalization is next.
