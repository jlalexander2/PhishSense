# UI Refinement — Phase 1: Navigation and Learner Dashboard

These are supplemental post-Milestone 9 visual and usability refinements, not a
formal development milestone. The existing nine-milestone roadmap is unchanged.

Local visual-review implementation on released v0.9.0. No version increment,
commit, tag, push, deployment, production connection or migration. Later UI
phases are not implemented. Scope follows the user's current Phase 1 brief.

## Architecture and preserved behavior

The dashboard route still uses one read-only repeatable-read connection,
`performance.dashboard_summary` and `gamification.dashboard`. No Python backend,
SQL, schema, metric calculation, response recording, participant assignment,
scoring, achievement threshold, adaptive/control schedule or corpus was changed.
The existing bounded response-time cursor remains intact. No full history is
loaded to render the dashboard. Summary counts are derived only from the
already-loaded badge list, without new queries or reward semantics.

The shared `learner_navigation.html` include and local `static/learner.css` supply
branding, an inline decorative shield, dashboard/training/history links, active
page semantics, upper-right Log Out and a skip link. Used on dashboard, analytics
results/history/logout, mistake patterns, inbox/training/feedback and authenticated
home. Login/register are outside this phase. Existing GET confirmation and
CSRF-protected POST logout are preserved. Mobile links wrap without a menu script.
Inbox/email content, company layout and training forms are preserved. Replacing
the old header's brand h1 required promoting the existing inbox/training/feedback
page title to h1, retaining its styling and meaning.

## Dashboard design

Palette: navy #142B43, blue #326B9C, green #237D68, background #F3F6FA and white
cards. Local system fonts, scoped CSS, inline shield and text indicators; no CDN,
tracking, external font/icon or other asset request. Visual status is also expressed
in text. Compact spacing, consistent borders/radii and visible focus are used.

Order: existing escaped username; prominent Start/Resume banner; five unchanged
completed-session metrics; side-by-side achievement/company summary cards; results,
mistake and history shortcuts; closed achievement and simulation disclosures; footer.
The trained-session history and reward qualifications remain available. Rewards
are explicitly cumulative and distinct from completed-session metrics.

Budget is shown only from the real active reward-session summary. With no active
reward-enabled session, the card says “No active budget” and explains the $100,000
starting rule instead of fabricating a current balance. Missing averages remain
em dashes. Rewards-disabled installations display their disabled state. Existing
badge descriptions, locked/earned dates, progress, eligibility, recent reward table,
financial consequences and disclaimers remain in native details/summary sections.
Summary-card links target content within disclosures, using native fragment
reveal behavior rather than script. Details remain keyboard operable.

## Validation evidence

- Final offline suite: 183 passed, 77 database cases deliberately deselected;
  native psycopg connections forbidden. Ten new cases cover empty/active/disabled/
  fully-earned dashboard states, escaping, metric values/order, closed details,
  local links and normal-text palette contrast. Existing assertions unchanged.
- Both existing dashboard DB cases passed in 4.48 s: exact projection/history
  equivalence and bounded cursor/needed-field retrieval. Eight successful
  instrumented connections, zero failures, high-water two, active zero; cleanup
  independently confirmed. This is not a fresh complete 77-case DB invocation.
- Existing guarded full browser regression passed both ten-email synthetic
  conditions, recorded metrics/rewards, ordering/balance/pairs, ten attachment
  fixtures, safe inspection and logout. Twenty-six axe states had zero detected
  violations; no external requests or downloads. Harness-owned schema removed.
- Focused current dashboard checks passed both conditions: native detail-link
  reveal, Enter/Space disclosure, skip-link focus, 320/390/768px no overflow,
  visible logout, real active budget, Resume Training and secure logout. Fourteen
  axe states include WCAG 2.2 AA rules: zero detected violations; zero external
  requests/downloads. Desktop/mobile synthetic screenshots saved privately.
- Tested text palette combinations meet 4.5:1. Axe still lists incomplete contrast
  checks for decorative aria-hidden arrows (non-text glyphs); these are not
  certified as passed. Prior login gradient and clipped analytics-table manual
  findings remain outside this phase and are not claimed resolved.
- Desktop and mobile captures were visually inspected. Final reward styles are
  scoped to `.ps-dashboard` to preserve other-page presentation. The final focused
  browser run is repeated after that scope adjustment.

Harness corrections are retained transparently: the first focused attempt used
an incorrect existing badge name; the second assumed GET logout ended a session;
the third compared nonbreaking whitespace literally. These new-harness errors
were corrected against actual source, with no application authentication change
or relaxed research assertions. Existing static-fixture browser serving now
allows exactly `/static/learner.css` so local fixtures can render the shared
header; arbitrary asset paths are not enabled.

No connection refusal occurred in the completed Phase 1 guarded DB/browser checks.
The historical intermittent Supabase refusal root cause remains unresolved. No
retry/pooling/routing/TLS changes were made. The complete v0.9.0 250-case evidence
is historical release evidence, separate from these scoped Phase 1 checks.
No fresh memory-profile improvement is claimed: bounded-dashboard implementation
is unchanged and the existing metric/cursor regressions pass.

## Isolation, cleanup and live review

Independent TEST inventory confirms the completed full-browser schema is absent,
with the same three unrelated review schemas preserved. A fresh owned manual
review namespace is intentionally retained with two researcher-enrolled synthetic
accounts. The server listens only at http://127.0.0.1:5010/login and remains running
for user review. Credentials, state, raw screenshots and diagnostics stay outside
Git in owner-private local folders. The reusable CLI's m8 directory prefix does
not select an old application version; it serves the current source.

Focused checks started one unanswered session per account: both should show
Resume Training, zero completed responses/metrics and the actual $100,000 active
fictional budget. Separate automated browser accounts supplied initial Start and
completed-session screenshots. No existing participant records were copied or
modified. Use separate browser profiles and the private credential files provided
in chat. Login email is distinct from the displayed pseudonymous username.

## Manual visual acceptance checklist (pending)

- [ ] Confirm branding, palette, compact spacing and requested dashboard order.
- [ ] In both profiles, confirm username, Resume action and zero-completed-session
  metric placeholders; use Start on a future new account if needed.
- [ ] Expand achievement and simulation details from summary-card links and from
  keyboard-focused summaries. Verify all descriptions, progress and disclaimers.
- [ ] Tab/Shift-Tab through header and cards, use skip link, confirm visible focus
  and no traps. Test VoiceOver names, headings, progress and disclosure states.
- [ ] Check 200% browser zoom and narrow mobile layout. Full screen-reader/reflow
  and contrast certification is not inferred from automated viewport checks.
- [ ] Confirm current-budget/cumulative-points/completed-performance distinction;
  after optional synthetic training, check updates without duplicated rewards.
- [ ] Verify header consistency on results/history/mistakes/training and secure
  confirmation logout; verify the Evercrest email layout/content is unchanged.
- [ ] Record remaining arrow contrast/manual accessibility observations.

After the user confirms review complete, stop only this review server, run the
existing guarded CLI cleanup with its private state path and independently
confirm that owned namespace absent. Preserve unrelated namespaces. Do not
cleanup during active review or publish changes without explicit authorization.

## Modified file scope

Templates: dashboard, new learner navigation include, analytics base, mistakes,
inbox, training, training feedback and authenticated home. Local asset:
`static/learner.css`. Tests: `tests/test_ui_refinement_dashboard.py`. Browser tooling:
new `scripts/verify_ui_refinement_phase1.py` and exact local stylesheet serving in
`scripts/milestone9_browser_worker.py`. This document records Phase 1 only.
Pre-existing `.env.example` and duplicate `performance_evidence/` remain untouched.

## User visual acceptance checkpoint

The user explicitly approved the Phase 1 dashboard layout, branding, palette,
compact metrics, expandable sections and shared header before Phase 2 began.
This is visual acceptance, not an item-level claim that previously unverified
VoiceOver, contrast or zoom checks were completed. Phase 2 investigation later
found the review accounts had accumulated additional unanswered sessions through
the existing GET training-entry flow after logout; the initial one-session setup
statement above is a historical checkpoint. See UI_REFINEMENT_PHASE2.md for confirmed
cause, preserved review records and the new isolated Phase 2 server.
