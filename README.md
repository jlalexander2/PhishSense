# PhishSense

**Version:** v0.9.1 (supplemental post-Milestone 9)

**Status:** Six supplemental UI phases and session persistence are accepted. Controlled regression and targeted contrast measurements passed; human accessibility checks remain pending. No full WCAG compliance or complete research readiness is claimed. Production deployment remains separately authorized.

**Project Type:** Master's Capstone — Cybersecurity Awareness Training

## Supplemental v0.9.1 source release

Six visually approved post-Milestone 9 UI refinement phases and the accepted
session-persistence correction are included in **v0.9.1**.
This is an authorized source release, not a production deployment.
Current local verification: **315 distinct passes (231 offline / 84 database)**
across controlled runs, successful browser workflows for both groups, and all
18 user-performed persistence checks passed. Research conditions, metrics, rewards,
scenario content and history are preserved. See [release readiness](V091_RELEASE_READINESS.md),
[session correction](SESSION_PERSISTENCE_CORRECTION.md) and [connection investigation](DATABASE_CONNECTION_INVESTIGATION.md).
The six targeted contrast states passed 240 instrumented samples (minimum 5.65:1).
[Human accessibility checks](UI_ACCESSIBILITY_REVIEW.md) and the intermittent refusal's root cause remain open;
no full WCAG certification or production readiness is implied. This work adds no
formal milestone to the existing nine-milestone roadmap.

## Project Overview

PhishSense is a browser-based phishing-awareness training application designed to help users recognize phishing emails through simulated workplace scenarios, interactive email classification, immediate educational feedback, and rule-based adaptive learning.

The application uses Python, Flask, PostgreSQL (Supabase), HTML, and CSS. Milestones 1–3 used SQLite.

PhishSense aims to provide a more engaging alternative to traditional phishing-awareness quizzes by allowing learners to review simulated emails in a realistic corporate inbox.

The long-term objective is to evaluate whether adaptive phishing-awareness training can improve users' ability to recognize phishing attempts compared with non-adaptive training.

## Current Development Version

**PhishSense v0.9.1 (supplemental post-Milestone 9)**

The v0.9.0 baseline added accessible, inert expandable attachment previews, improved
focus/contrast/ARIA behavior, and documented its regression evidence:
250 distinct passing cases across controlled runs (173 offline / 77 database).
Adaptive/control rules, participant identity, balanced selection, gamification,
historical records and dashboard metrics remain unchanged. Controlled memory
verification confirms lower temporary dashboard allocations, with no demonstrated
retained-memory/RSS benefit and a measured latency tradeoff.
The user reported successful manual testing of reviewed functionality; unspecified
VoiceOver, keyboard and responsive-table human checks remain unconfirmed. The six
contrast states received separate passing instrumented measurements for v0.9.1.
See [Milestone 9](MILESTONE9.md) and [performance evidence](MILESTONE9_PERFORMANCE.md).

Implemented features include:

- User registration and login
- Secure password hashing
- Session-based authentication
- Personalized learner dashboard
- Simulated corporate email inbox
- Ten-email training sessions
- Phishing and legitimate email classification
- Written explanations for classification decisions
- Confidence ratings from 1 to 5
- Immediate educational feedback
- Training progress tracking
- Prevention of duplicate responses within a training session
- Supabase PostgreSQL storage of scenarios, sessions, and responses
- Five-response adaptive evaluations using accuracy, response time, and confidence
- Performance-independent control schedule and sequential completion
- Matched-pair exclusion for advanced scenarios
- Learner-specific recurring-mistake tracking and read-only summary
- Session accuracy, average response time, confidence distributions, and difficulty breakdowns
- Learner-owned results, written reasoning review, and completed-session history
- Atomic ten-response completion and protected next-session starts

Pseudonymous enrollment and explicit group assignment are implemented in the restricted TEST-only researcher CLI. Researcher dashboards, exports, additional research administration and formal assessments remain future work. Production gamification/enrollment activation requires separate authorization.

## Evercrest Group: Simulated Training Environment

PhishSense uses a fictional organization named **Evercrest Group** to provide a consistent workplace setting for its training scenarios.

Instead of answering isolated quiz questions, learners interact with a simulated employee inbox containing phishing and legitimate messages.

The inbox displays email senders, subject lines, and review statuses. Learners complete messages in the required order, classify each email, and receive immediate feedback.

The interface also displays a progress bar showing how many emails have been reviewed during the current training session.

Evercrest Group now supports eight learner achievements, 100 points per correct
classification, a 250-point completion bonus and a fictional $100,000 session
budget. Missed phishing costs $10,000 and false alarms $2,500 in simulated funds.
There are no real monetary consequences or actual cybersecurity loss estimates.
Both research groups receive identical rewards; only newly enrolled reward-enabled
sessions count, with no historical backfill. Existing installations require the
separately authorized migration described below before rewards are enabled.

## Technologies

- **Python:** Application logic and database operations
- **Flask:** Web application framework
- **PostgreSQL / Supabase:** Relational database (Milestone 4 migration)
- **SQL:** Database schema and queries
- **HTML:** Application interfaces
- **CSS:** Interface styling
- **Werkzeug:** Password hashing and verification
- **Visual Studio Code:** Development environment
- **Git and GitHub:** Version control

## Database Architecture

PhishSense uses five application tables: users, training_scenarios, training_sessions, training_responses, and difficulty_evaluations.

### Users

Stores account information, including usernames, email addresses, password hashes, and account creation dates.

### Training Scenarios

Stores simulated phishing and legitimate emails.

Scenario information includes:

- Sender name and email address
- Email subject and body
- Correct classification
- Difficulty level
- Educational explanation
- Phishing intent and technique, where applicable
- Scenario source information

### Training Sessions

Tracks individual training sessions associated with registered users.

The database structure supports pre-tests, training sessions, and post-tests.

### Training Responses

Records individual learner responses, including:

- Training session identifier
- Scenario identifier
- Selected classification
- Classification accuracy
- Written reasoning
- Confidence rating
- Response time
- Scenario difficulty at the time of the response

### Difficulty Evaluations

Stores each five-response block's accuracy, median response time, mean confidence,
previous/proposed/applied difficulty, decision reason, group snapshot, and protocol
version. Protocol versions describe training behavior; they are independent of the
application release version.

### Database Relationships

- One user can have multiple training sessions.
- One training session can contain multiple responses.
- Each training response references a training scenario.
- Each difficulty evaluation references its training session.

Foreign-key relationships are used to maintain referential integrity.

## Milestone 4: baseline and adaptive training

T14/T15 now use the approved five-response rules and intermediate baseline.
See [ADAPTIVE_TRAINING.md](ADAPTIVE_TRAINING.md) for thresholds, selection,
group handling, research audit records, availability limits, and schema setup.
New sessions enforce response order for both groups. Controls use the approved
fixed mixed schedule, gated on six intermediate, two easy and two pair-compatible
hard scenarios. The approved pool now contains 7 easy, 12 intermediate and
8 advanced scenarios. Pair exclusion applies to both research groups.
Existing session versions and historical results are preserved.
Existing and newly registered accounts remain **unassigned and non-adaptive**
until explicitly assigned under the study protocol. Experimental learners can
receive five pair-compatible hard scenarios after qualifying baseline performance.
The hard pool has no spare independent capacity; expand and pilot it before
participant research. See [SCENARIO_INTEGRATION.md](SCENARIO_INTEGRATION.md).

Milestone 4 also includes a read-only learner mistake summary at `/mistakes`.
Two incorrect responses of the same type are recurring; missed phishing and
false alarms are tracked separately across training sessions. Exact existing
technique/objective associations are shown where available. See
[MISTAKE_TRACKING.md](MISTAKE_TRACKING.md). No migration or adaptive-rule change
is required. Researcher administration and exports remain deferred to Milestone 5.

## Application Workflow

The current training workflow follows these steps:

1. A learner creates an account or logs in.
2. The learner accesses the PhishSense dashboard.
3. The learner opens the Evercrest Group employee inbox.
4. The application presents ten training scenarios.
5. The learner opens the next available email; later emails remain locked.
6. The learner reviews the sender, subject, and message content.
7. The learner classifies the message as phishing or legitimate.
8. The learner provides a written explanation.
9. The learner selects a confidence rating.
10. The application records the response in PostgreSQL.
11. The learner receives immediate educational feedback.
12. The learner returns to the inbox, where progress and review status are updated.

The current prototype supports the core workflow. Remaining research and deployment work requires separate authorization.

## Development Progress

### Milestone 1: Database Foundation

Completed:

- Created the initial SQLite database schema.
- Implemented the users, training_scenarios, training_sessions, and training_responses tables.
- Established primary-key and foreign-key relationships.
- Verified database integrity.
- Tested foreign-key enforcement.
- Confirmed that temporary test records could be rolled back.

### Milestone 2: User Authentication and Dashboard

Completed:

- Created the Flask web application.
- Implemented user registration.
- Connected registration to the SQLite database.
- Implemented password hashing.
- Added login and logout functionality.
- Implemented session-based authentication.
- Created a personalized learner dashboard.
- Added initial navigation and placeholder pages.
- Verified authentication and protected-route behavior.

### Milestone 3: Interactive Training Prototype

Completed:

- Reviewed and adapted phishing and legitimate email scenarios.
- Created a scenario import script.
- Populated the training database with approved prototype scenarios.
- Introduced the fictional Evercrest Group environment.
- Developed a simulated employee inbox.
- Implemented ten-email training sessions.
- Added email selection and review-status tracking.
- Implemented phishing and legitimate classification.
- Added required written reasoning.
- Added confidence ratings.
- Implemented immediate educational feedback.
- Added training progress tracking.
- Extended database response recording.
- Tested the classification and feedback workflow.
- Verified that the inbox updates after a completed response.

The Milestone 3 prototype establishes the foundation for adaptive training and future gamification.

### Milestone 4: Adaptive Training and Recurring Mistakes

Completed:

- Migrated SQLite storage to Supabase PostgreSQL with verified TLS.
- Added five-response experimental difficulty evaluation and fixed control scheduling.
- Preserved ten-email sequential training and existing response feedback/progress.
- Expanded the approved scenario pool to 27 emails and enforced advanced matched-pair exclusions.
- Added learner-specific recurring-mistake counts and a read-only summary.
- Validated the completed application with 52 passing Supabase tests and synthetic browser workflows.

The Milestone 4 release remains available as **v0.4.0**.

### Milestone 5: Performance Analytics and Session Results

T20–T24 are complete: session calculations, completed-session comparisons, atomic
session completion, learner results and training history. The full Supabase suite
passes 69 tests with zero failures and zero skips. See [MILESTONE5.md](MILESTONE5.md).
Researcher dashboards, exports and research administration remain future work.

## Historical Milestone 6 checkpoint — Security and Functional Verification

**Historical checkpoint:** this section records the original Milestone 6 status; current verification is documented in [MILESTONE8.md](MILESTONE8.md).

Feature development is stopped. See [MILESTONE6_HANDOFF.md](MILESTONE6_HANDOFF.md)
for the final checklist, exact test status and safe verification resume point.

Local development adds learner dashboard progress summaries, bounded form inputs,
account-form CSRF protection, logout confirmation, and browser content-safety
headers. T25–T30 verification preserves the approved adaptive/control protocol and
uses the separate disposable test project. The locally approved balanced-selection
protocol applies only to new sessions: 2 phishing / 3 legitimate intermediate
baseline items, then 3 phishing / 2 legitimate, preserving control difficulties
and the experimental evaluator. Older sessions retain their protocol and plans.
See [BALANCED_SELECTION.md](BALANCED_SELECTION.md) and
[MILESTONE6_STATUS.md](MILESTONE6_STATUS.md) for current validation and limitations.
At that checkpoint the published release was v0.5.0; current source version is v0.9.1.
The [email realism refinement](SCENARIO_REALISM.md) adds inert link inspection and
attachment presentation; 27 proposed corpus revisions remain separate drafts
pending review, with no production import. Revision 2 can be inspected in the
isolated disposable-project browser review at `http://127.0.0.1:5006/review` while
its local launcher is running; this reviewer route is not part of the normal app.

## Research Overview

PhishSense is being developed as both a software application and a research project.

The proposed study will investigate whether adaptive phishing-awareness training improves phishing identification performance compared with non-adaptive training.

### Proposed Research Design

The current study design proposes approximately 30 participants divided into two groups:

- **Control Group:** Approximately 15 participants receiving non-adaptive phishing-awareness training.
- **Experimental Group:** Approximately 15 participants receiving adaptive phishing-awareness training.

Both groups are intended to use a comparable training interface.

The primary difference will be whether the training difficulty and scenario selection adapt to learner performance.

### Planned Performance Measures

The application is being designed to collect:

- Classification accuracy
- Response time
- Confidence ratings
- Written explanations for classification decisions
- Scenario difficulty
- Training session progress

These measures may support comparisons between the control and experimental groups.

### Current Research Status

The proposed study design has been outlined, and the application now includes initial mechanisms for collecting training responses.

The adaptive and fixed control workflows are implemented and validated. Formal participant evaluation and research administration remain future work.

No formal participant-study findings are reported at this stage.

Participant recruitment and research data collection will be conducted only after the required approvals are obtained.

## Training Scenario Dataset and Attribution

The initial PhishSense training scenarios were developed using a publicly available phishing and benign email dataset as source material.

**Dataset:** Phishing and Benign Email Dataset  
**Repository:** Teddyha/phishing_benign_email_dataset  
**Platform:** Hugging Face  
**Source:** https://huggingface.co/datasets/Teddyha/phishing_benign_email_dataset

The Teddyha dataset repository identifies itself as a duplicate of:

https://huggingface.co/datasets/darkknight25/phishing_benign_email_dataset

The dataset contains examples of phishing and legitimate emails with classification labels and associated information about phishing techniques, intent, and targets.

For PhishSense, selected examples were reviewed and adapted into training scenarios compatible with the application's database structure.

Adaptations include preparing sender information, educational explanations, difficulty classifications, and simulated representations of potentially unsafe content.

The original dataset and the adapted PhishSense scenarios should not be treated as independently authored source material.

The dataset is identified as being distributed under the MIT License. Any redistribution of adapted dataset content must retain the applicable copyright and license notices.

The current prototype scenarios are intended for educational simulation, not real-world phishing activity.

## Project Structure

The repository includes the following components:

| File or Directory | Purpose |
|---|---|
| `VERSION` | Application release version (independent of training protocol versions) |
| `app.py` | Main Flask application |
| `adaptive.py` | Approved adaptive/control selection and difficulty rules |
| `mistakes.py` | Read-only recurring-mistake summaries |
| `performance.py` | Session metrics, completion, and learner history |
| `validation_support.py` | Fail-closed separation of test and production projects |
| `scripts/validate_milestone6.py` | Guarded TEST-only validation, private diagnostics and cleanup inventories |
| `gamification.py` | Versioned reward rules and transactional ledgers |
| `participants.py` | Pseudonyms, capacity enforcement and enrollment service |
| `scripts/manage_participants.py` | Owned TEST review preparation, enrollment, serving and cleanup |
| `test_diagnostics.py` | TEST-only connection metrics and owned-schema manifests |
| `database.py` | Verified-TLS PostgreSQL connections |
| `schema.sql` | PostgreSQL database schema |
| `import_scenarios.py` | Imports approved training scenarios |
| `templates/` | HTML application templates |
| `templates/dashboard.html` | Learner dashboard |
| `templates/inbox.html` | Simulated corporate inbox |
| `templates/training.html` | Email review and classification |
| `templates/training_feedback.html` | Educational feedback |
| `templates/login.html` | Login interface |
| `templates/register.html` | Registration interface |
| `data/scenarios_approved_for_prototype.jsonl` | Approved prototype training scenarios |
| `README.md` | Project documentation |

SQLite database files, local database backups, and the Python virtual environment are excluded from version control.

## Supabase PostgreSQL setup

The runtime now uses PostgreSQL through psycopg. Supabase authentication is not
used: Flask sessions and existing Werkzeug password hashes are retained. The
Evercrest training interface is preserved. The existing SQLite data has been migrated and the adaptive/control workflows tested
against Supabase. See `MIGRATION_REPORT.md` for validation details.

1. Create a separate Supabase development project. Obtain the direct or **session
   pooler** PostgreSQL URI from Connect (session mode supports IPv4). Download the
   project CA certificate if needed (see TLS trust below). See [Supabase connections](https://supabase.com/docs/guides/database/connecting-to-postgres).
2. Create/activate a virtual environment, then install dependencies:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   python -m pip install -r requirements.txt
   cp .env.example .env
   python -c 'import secrets; print(secrets.token_hex(32))'
   ```

3. Edit ignored `.env` locally: set `DATABASE_URL`, `PGSSLROOTCERT` (absolute CA
   certificate path), and `PHISHSENSE_SECRET_KEY` (generated value). URL-encode
   special characters in the database password. Never paste credentials into
   issues/chat or commit them. `.env` loads automatically; exported variables
   take precedence. TLS always uses `verify-full`, even if the URI requests less.
   Use a database role that can access the tables; the schema owner works for
   initial development. RLS is enabled with no Data API policies, so browser
   anonymous/authenticated roles cannot read learner data. A restricted backend
   role needs explicit grants and an appropriate RLS policy before use.
4. Review `schema.sql` and confirm the target has none of the five application
   tables. After approving that target, initialize it once:

   ```bash
   python -c 'from database import get_db_connection; from pathlib import Path; c=get_db_connection(); c.execute(Path("schema.sql").read_text()); c.commit(); c.close()'
   ```

   This is transactional and intentionally fails on existing tables rather than
   silently treating an incompatible schema as current. Do not drop existing
   tables. No schema initialization occurs automatically at application startup.
5. Preview the existing SQLite database (read-only, counts only):

   ```bash
   python migrate_sqlite.py phishsense.db
   ```

   Review counts and approve uploading these accounts/responses to your chosen
   Supabase project before running:

   ```bash
   python migrate_sqlite.py phishsense.db --apply
   ```

   Type `MIGRATE` when prompted. All four target tables must be empty. Copying is
   atomic, retains IDs, hashes, scenario fields and responses, verifies field
   values, and resets identity counters transactionally. SQLite timestamps without
   a timezone are interpreted as UTC (SQLite CURRENT_TIMESTAMP convention).
   The source and backups are never written. The tool locks target tables during
   copying; run it before starting the app. A failure rolls back the copy. Do not
   import scenarios first if you intend to migrate existing records.
6. For a fresh installation without legacy records, preview approved scenarios
   with `python import_scenarios.py`, then run `python import_scenarios.py --import`
   and type `IMPORT`. Importing skips existing source IDs, validates approval,
   and commits atomically. Review the dataset before uploading it.
7. Start with `python app.py`. Visit http://127.0.0.1:5000. Keep the Flask secret
   stable to preserve signed sessions; a changed secret requires logging in again.
   Debug mode is off by default. This remains a development application.
   When hosted over HTTPS, set `PHISHSENSE_HTTPS=true` to enable Secure session
   cookies. Leave it false for local HTTP. Account forms require their rendered
   form token; Log Out now asks for confirmation before clearing the session.

### TLS trust and read-only connection check

`database.py` always enforces `sslmode=verify-full`, checking the certificate
chain and hostname. `PGSSLROOTCERT=system` (or unset/blank) uses libpq's
OpenSSL trust store on libpq 16+. This is not necessarily the macOS Keychain.
An absolute path to a trusted PEM CA bundle is also supported. Missing explicit
CA files fail with a configuration error; verification is never weakened.

The configured session pooler failed verification with both the driver's system
store and `/etc/ssl/cert.pem` during development. Supabase's public CA was fetched
with verified HTTPS from
`https://supabase-downloads.s3-ap-southeast-1.amazonaws.com/prod/ssl/prod-ca-2021.crt`
and saved locally as ignored `certs/supabase-ca.crt`. The local `.env` points to
that file. Using it now passes database authentication and verified TLS connection checks.
The migration and Supabase workflow validation are recorded in `MIGRATION_REPORT.md`.
Supabase documents its CA requirement in [SSL enforcement](https://supabase.com/docs/guides/platform/ssl-enforcement).

Run `python scripts/check_connection.py` for a credential-safe diagnostic. It
opens a read-only transaction and runs only `SELECT 1`; it does not initialize
tables, migrate data, or print connection strings or raw driver errors.

### Automated migration validation

```bash
python -m pytest -q
```

Without `TEST_DATABASE_URL`, configuration checks run and PostgreSQL integration
tests explicitly skip. For Supabase validation, put a **separate development
project's** direct/session-pooler URI in `TEST_DATABASE_URL` in `.env`; configure
its certificate through `PGSSLROOTCERT`. The role must create/drop schemas.
Tests create a unique `phishsense_test_*` schema, use synthetic accounts and
scenarios, then drop only that generated schema. They exercise registration,
duplicate registration, password verification, authentication, import idempotency,
ten-email completion, classification, reasoning, confidence, feedback, progress,
invalid/replayed submissions, constraints, rollback, and SQLite migration.
No public application tables or real user records are used by these tests.
Do not treat skipped tests as evidence of a successful migration.

After automated tests pass against Supabase, migrate the approved source and
manually verify login with an existing account, Evercrest inbox submission,
feedback and progress. Record results without capturing credentials or personal
data. Keep SQLite backups for rollback; to run the old SQLite application, use a
separate checkout of the Milestone 3 version. New PostgreSQL responses are not
synchronized back to SQLite.

## Testing and Validation

### Database Testing

- Created and verified the initial database tables.
- Tested foreign-key enforcement.
- Verified database integrity.
- Confirmed that test records could be rolled back.

### Authentication Testing

- Tested user registration.
- Tested login and logout.
- Verified password hashing.
- Verified protected-page redirects.
- Confirmed personalized dashboard access.

### Training Workflow Testing

- Confirmed that the simulated inbox loads.
- Verified that ten scenarios are displayed.
- Opened a training email.
- Submitted a classification, written explanation, and confidence rating.
- Confirmed that educational feedback displays.
- Returned to the inbox.
- Verified that progress increased after the response.
- Confirmed that the reviewed email was marked as completed.

Initial SQLite response recording has also been verified.

The current local suite contains 315 tests, with passing evidence across controlled runs (231 offline and 84 DB-dependent); the released v0.9.0 suite contained 250 and the released Milestone 5 suite contained 69. See [TESTING.md](TESTING.md) for coverage, isolation, and validation instructions.

## Planned Development

Future work within approved project scope (not additional formal milestones) includes:

1. Piloting the refined simulated email corpus with approved participants.
2. Evaluating the implemented inert links and expandable attachment previews.
3. Expanding and piloting the approved scenario pool.
4. Preparing authorized live recruitment/deployment and further research administration.
5. Adding pre-training and post-training assessments.
6. Extending learner performance visualization.
7. Developing approved researcher analytics and exports.
8. Piloting the implemented gamification under approved research conditions.
9. Expanding application testing.
10. Preparing the application for approved research participation.

## Current Limitations

PhishSense remains an early-stage prototype.

The following features are not yet complete:

- Production activation of gamification (separately authorized migration required)
- Researcher dashboards and exports
- Pre-test and post-test workflows
- Production activation of participant enrollment and recruitment-registry procedures
- Complete research evaluation
- Production deployment and security hardening

The current prototype demonstrates the core training experience and establishes the foundation for continued development.

## Version History

| Version | Milestone | Description |
|---|---|---|
| v0.1.0 | Milestone 1 | SQLite database foundation |
| v0.2.0 | Milestone 2 | User authentication and learner dashboard |
| v0.3.0 | Milestone 3 | Simulated inbox, classification, feedback, and response tracking |
| v0.4.0 | Milestone 4 | Supabase migration, adaptive/control workflows, matched pairs, and recurring-mistake tracking |
| v0.5.0 | Milestone 5 | Performance analytics, atomic session completion, learner results, and training history |
| v0.6.0 | Milestone 6 | Security and workflow verification, realistic email presentation and balanced selection; original validation checkpoint retained in historical notes |
| v0.7.0 | Milestone 7 | Achievements, points, fictional company budget, dashboard memory optimization and guarded testing diagnostics |
| v0.8.0 | Milestone 8 | Pseudonymous participant enrollment, explicit 15/15 assignment, identity protection and data linkage |
| v0.9.0 | Milestone 9 | Inert attachment inspection, accessibility repairs, complete controlled regression and performance verification |
| v0.9.1 | Supplemental post-Milestone 9 | Six approved UI refinement phases and accepted session persistence; no roadmap expansion |

## Project Status

**Current Version: v0.9.1 (supplemental post-Milestone 9)**

Release metadata is recorded in [VERSION](VERSION). See [v0.9.1 notes](releases/v0.9.1.md),
[CHANGELOG](CHANGELOG.md), [Milestone 9](MILESTONE9.md), and [testing evidence](TESTING.md).
Historical milestone documents preserve the evidence available at those checkpoints.
A Git tag identifies source code; it does not apply migrations or deploy the app.

PhishSense is under active development as part of a master's capstone project.

The current application includes adaptive and fixed-control training, immediate feedback, recurring-mistake summaries, progress recording, session results, and training history. Future development will address research administration, evaluation, and other planned features.

## Milestone 4 submission materials

- [Research implementation update](research/Milestone4_Research_Progress.md)
- [Automated testing and submission validation](TESTING.md)
- [Adaptive and control rules](ADAPTIVE_TRAINING.md)
- [Recurring-mistake tracking](MISTAKE_TRACKING.md)
- [Scenario integration and capacity](SCENARIO_INTEGRATION.md)

Local recording helpers, walkthroughs containing synthetic login details, raw
unreviewed datasets, credentials, database files and generated artifacts are
intentionally excluded from version control. Never rerun migrations/imports on an
existing installation merely to demonstrate the application.

## Local scenario review

All 27 refined emails remain local review candidates in
`data/scenario_realism_drafts.json`, with source snapshots and reviewer-only audits
preserved. No production corpus replacement has occurred. Existing review-server
snapshots on ports 5006–5008 can be stale; use the
[attachment/corpus verification report](MILESTONE6_ATTACHMENT_CORPUS_VERIFICATION.md)
for routing and safe review options. Reviewer pages deliberately include answers
and must not be used as participant training pages.

The former v3 control plan's 9/1 imbalance is documented historically. Approved
`rules-v4-balanced-selection` now applies 5P/5L balance to new sessions only,
preserving older plans, thresholds, control difficulties and pair exclusions.
See [BALANCED_SELECTION.md](BALANCED_SELECTION.md). Attachments remain static and
inert; expandable inspection is deferred and not part of this release.

## Historical Milestone 7 verification and deployment boundary

Eight achievements, points, the fictional company budget and learner-facing
reward summaries use `gamification-v1`, independently of adaptive protocol
`rules-v4-balanced-selection`. Earlier sessions are not backfilled or enrolled
on resume. Both groups retain the approved ten-email workflows and matched-pair
exclusions. That v0.7.0 scope did not introduce Milestone 8 enrollment features.

Evidence: **211 distinct passing automated cases: 145 offline and 66 database
cases across recorded runs**, not one comprehensive invocation. The 24 previously
pending/blocked DB cases passed in controlled runs. Nine successful runs measured
419 successful connections, no failed connection establishments, high-water two
and zero active clients at exit. Cleanup was verified; unrelated review schemas
were preserved. Earlier intermittent refusals remain unexplained.

The user reports successful manual browser testing of the gamification features
tested, without an itemized checklist. Unspecified accessibility, boundary and
cross-group observations remain unconfirmed; see MILESTONE7.md. The reviewed
browser environment has been stopped and its own temporary schema removed.

**Production prerequisite — not authorized or performed:** existing deployments
need explicit authorization and a controlled application of
[migrations/006_gamification.sql](migrations/006_gamification.sql), including backup,
role/policy review and post-migration verification. Do not reapply full schema.sql
to an existing database. The app does not auto-migrate; without reward tables it
continues existing training with rewards disabled. No production data was changed.

## Memory performance evidence

The dashboard optimization avoids full training-history materialization and uses
bounded streaming for response times while preserving existing metric semantics.
The historical v0.6.0 synthetic comparison measured a 96.1% reduction in the
incremental dashboard Python allocation peak, **not total process memory**.
No retained-memory/RSS improvement or memory leak fix was established. These
historical measurements were not rerun for v0.7.0 or v0.8.0. See [the performance report](PERFORMANCE_TESTING_MEMORY.md)
and [reviewed figures](IEEE_Performance_Figures/). Profiling tools remain TEST-only;
private diagnostics, raw profiles and account credentials are excluded.


## Milestone 8 — Participant management and assignment

- Unique opaque P- usernames do not encode personal identity, group or performance.
- Authorized local researcher CLI creates new pseudonymous accounts and explicitly
  chooses experimental or control, with 15 enrollment slots in each condition.
- Database uniqueness, transaction locking and immutable identity constraints
  protect assignments; simultaneous last-slot attempts admit only one account.
- New training sessions reference the enrollment; responses, metrics and rewards
  retain existing session linkage. No existing account/history is backfilled.
- No learner enrollment/group-edit route, researcher reporting dashboard, export,
  assessment or Milestone 9 implementation is included.

Validation: **237 distinct tests passed across controlled runs: 160 offline and
77 database cases**, zero failures/skips. Tests include genuine concurrent
capacity races, duplicate/rollback handling, two-session identity/isolation,
old-account compatibility, complete adaptive/control regression, and migration
007 over populated synthetic v0.7.0 records. This is not one monolithic invocation.
1,807 successful native connections/closures were measured; no refusal occurred
in that window. Earlier intermittent refusals remain unexplained.

The user confirmed successful manual acceptance and screencast completion.
Individual manual observations/screenshots were not supplied, so detailed
checkboxes are not independently certified. The review server was stopped and
its own TEST schema removed; a separate inventory confirmed cleanup and retained
three unrelated review schemas. Private files and participant records are excluded.

**Production prerequisite:** migrations 006 and 007 have not been applied to
production. Their execution requires separate explicit authorization and backup,
role/policy, rollback and deployment review. Never run full schema.sql over an
existing database. The researcher CLI remains TEST-only; production enrollment
requires separate approved deployment support. A Git source release does not
activate production features. Researchers must issue one account per recruited
person; pseudonyms cannot identify duplicate human recruitment. See MILESTONE8.md
for commands, trust boundaries, retention/reassignment limitations and evidence.
