# Supplemental UI accessibility evidence — v0.9.1

Authorized source release VERSION: **0.9.1**. This report concerns the six approved
post-Milestone 9 UI phases and accepted session-persistence correction. It is not a
new formal milestone, WCAG certification or assertion of full WCAG 2.2 AA compliance.

## Recorded automated evidence

The most recent guarded Chrome workflow checked 37 screen instances with local
axe-core: zero reported violations and six incomplete color-contrast rule instances.
Both research conditions completed ten responses, with actual logout/login after
response five. Native attachment disclosures, inert content, local-only requests,
responsive layouts and keyboard table navigation have recorded browser evidence.
Those results are separate from the 315 distinct passing pytest cases (231 offline,
84 database) and the user's 18 passed manual session-persistence checks.

The six contrast instances have now received targeted instrumented measurements.
Original axe reports are retained unchanged; their incomplete findings have not
been relabeled as automated axe passes.

## Targeted contrast measurement, December 11, 2026

Six static fixture states were rendered from the **current application templates**
and local CSS, with synthetic completed sessions/rewards. Rendering patched native
and application database connections to fail; no database was accessed. Chrome
158.0.8127.108 loaded the fixtures from a loopback-only temporary server; all
external requests were blocked (zero attempted). No credentials were used.

The measurement targets were the actual selectors in the preceding axe incomplete
report. Each clipped table target was scrolled into view before sampling. Computed
foreground and ancestor background colors were resolved, alpha-composited onto the
opaque page background, converted from sRGB to relative luminance, then measured
using `(lighter + 0.05) / (darker + 0.05)`. The script rejected background images or
non-unit element opacity rather than assuming those cases passed. All targets were
sampled at **320px and 390px widths**, in normal and hover states, using a strict
**4.5:1 threshold**, including decorative arrow glyphs.

| Previously incomplete state | Samples | Minimum ratio | Targeted result |
|---|---:|---:|---|
| Control dashboard arrows | 16 | 5.65:1 | Pass |
| Experimental dashboard arrows | 16 | 5.65:1 | Pass |
| Control results clipped table text | 84 | 14.42:1 | Pass |
| Experimental results clipped table text | 76 | 14.42:1 | Pass |
| Control history clipped table text | 28 | 14.42:1 | Pass |
| Experimental history clipped table text | 20 | 14.42:1 | Pass |

**240 samples passed; zero failed; zero external requests.** Unequal table counts
reflect differing recorded selectors/content states, not different styling. These
are 240 measurements, not 240 additional regression tests. The arrows are hidden
from assistive technology and accompany named links, but were still measured.
The temporary local measurement server was closed when the worker finished.

Private methodology scripts, fixture JSON, full computed-color measurements and
screenshots are retained in `/private/tmp/phishsense-v091-contrast/` (`render.py`,
`measure.py`, `report.json`). They are local verification artifacts and excluded
from the proposed commit. The render fixture initially omitted reward fields,
causing selector/render errors; the complete fixture was corrected before the
successful measurement. Neither the templates nor the approved design was changed.

## Human checks still required — not marked passed

Visual approval of all six phases and the user's 18 persistence checks are accepted.
VoiceOver activation/audibility was previously confirmed. Neither implies the
following item-level accessibility checks were performed:

- [ ] **VoiceOver:** verify landmarks, heading order, field labels, validation/error
  announcements, required reasoning/confidence, feedback outcome, and attachment/
  link disclosure expanded/collapsed state. Confirm no decorative icon noise.
- [ ] **Keyboard only:** traverse all learner pages using Tab/Shift-Tab; activate
  skip links, disclosure controls and forms with Enter/Space; verify logical focus,
  no trap, visible focus and no focus hidden by headers or scroll containers.
- [ ] **Zoom/reflow:** use actual browser 200% zoom and a narrow viewport; confirm
  readable fields/navigation, no lost actions, and that only intended tables pan
  horizontally. Programmatic viewport checks are not human zoom acceptance.
- [ ] **Tables with VoiceOver/keyboard:** reveal the rightmost columns, verify table
  captions/headers and named regions, read values in context, and follow historical
  result links. Confirm scroll position and focus remain understandable.
- [ ] **Visual interaction states:** check focus outlines, disabled/locked items,
  errors and selection indicators on the actual display, including expanded
  controls. Targeted text ratios above do not verify every non-text UI boundary,
  focus state, browser/OS setting or high-contrast mode.

Record browser/OS, page/state, observed result and pass/fail for each check. Both
conditions share the same UI; verify representative workflows in each. No further
styling change is proposed here. A failing manual finding needs review before a
claim of complete accessibility verification can be made.
