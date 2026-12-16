# apple.com navigation header — keyboard-accessibility audit findings

Date: 2026-12-08 · Target: <https://www.apple.com/> (home page, US English)
Bundle: `globalheader.umd.js` — 166,301 B, 91 lines, minified, no source map
Patch: `globalheader-a11y-patch-all-2026-12-08.md` (8 substitutions: 1a–1c, 2a–2d, 2e)
Summary: `apple-header-a11y-work-summary-2026-12-08.pdf` (two-page PDF of the work)

This is the findings summary; the edits themselves live in the patch note. It was rewritten
after the original per-part notes were merged and removed.

## What was wrong

1. **Flyout panels were unnamed.** Every `.globalnav-flyout` panel was a bare `div` — no
   `role`, no accessible name — so an AT user opening the bag, a category menu or the
   mobile drawer landed in an unnamed region. 14 panels in all: 11 category flyouts, the
   bag, the search panel (already `role="search"` + named — not a defect) and the drawer.
2. **`.globalnav-content` was a dialog with a broken label.** On open the shipped code set
   `role="dialog"`, `aria-modal="true"`, `tabindex="-1"` and `aria-label="…"` inside 300 ms
   — but read the label from the **flyout element** (`e.getAttribute("data-topnav-flyout-label")`),
   which carries no such attribute. The attribute name lives on the item's `li`. Result: the
   dialog's accessible name was the literal string `"null"`.
3. **The dialog attributes were written outside the compact branch.** The ternary that was
   supposed to make them compact-only wrapped the `setTimeout` but the writes themselves were
   reachable in both layouts, and close removed four attributes unconditionally.
4. **Escape with focus on the menu trigger threw.** With focus still on
   `#globalnav-menutrigger-button`, Escape closed the drawer, focus fell to `BODY`, and the
   console showed `TypeError: null is not an object (evaluating 'i.focus')` at
   `globalheader.umd.js:1:43637` (`_onFlyoutDocumentKeyDown`, `_lastFlyoutTrigger` is `null`
   on that route).

## What was measured live (≤480 px viewport, shipped site, unpatched)

| Observation | Result |
|---|---|
| drawer panel element | `div.globalnav-flyout[data-topnav-flyout="menu"]`; `role`, `aria-label`, `id` all absent |
| open, ~312 ms | `.globalnav-content` gains `role="dialog"`, `aria-label="Menu"`, `aria-modal="true"`, `tabindex="-1"`; focus moves into the drawer's first visible link ("Store") |
| same tick | `#globalnav-menutrigger-button` `aria-label` flips **"Menu" → "Close"** |
| on close | the four attributes are **deleted**, not blanked |
| Escape, focus inside the drawer | closes; focus **returns** to `#globalnav-menutrigger-button` (~313 ms) |
| Escape, focus still on the trigger | closes; focus on `BODY`; the 2e `TypeError` |
| open timing | panel visible immediately; the attributes and focus move land together at ~300 ms |
| drawer naming (`#globalnav-submenu-menu`) | **not observable** — the id exists only in the patch until a build ships |

The other 13 panels (11 categories + bag + search) were checked in an earlier live pass and
all reported named. Desktop (≥834 px) is **source-level only**: the device viewport is pinned
at 402 px and `resizeTo` is a no-op.

## Residuals, not fixed by the eight edits

* **`aria-controls` on the drawer trigger still points at `globalnav-list`**, not at the
  flyout. Left deliberately: the panel is named by its own `aria-label`, and repointing the
  button's relationship would change its meaning for every AT user; `aria-controls` support
  is thin anyway. A one-attribute edit in `ao` if wanted — as its own change.
* **The drawer's `aria-label="Menu"` is static** while the trigger's label flips
  Menu ⇄ Close. Deliberate: a panel named "Close" would be worse, and the open/closed state
  stays on the button.
* **`role="dialog"` sits on the shared `.globalnav-content` wrapper**, so two flyouts opened
  in one session share one label. §1 is for the panels themselves; the wrapper stays a wrapper.
* **Desktop `aria-expanded` / Escape paths** are source reading only: the compact layout
  keeps `aria-expanded` at `"false"` by design, desktop flips it. The desktop Escape restore
  and the `scroll`/`mouseleave` focus-loss paths were not measured.
* **Other page-wide residuals from the wider audit**, still open and outside this patch:
  footer ships `role="contentinfo" aria-hidden="true"` until a real scroll; 18
  `role="tabpanel"` elements with 9 duplicate ids across two galleries; the header trigger's
  `aria-expanded` is `null` on compact.

## Verification carried out on the patch

* Each of the eight old strings occurs **exactly once** in the shipped bundle; offsets and
  byte deltas are tabulated in the patch note (166,301 → 166,673 → 166,676 B, 91 lines).
* Patched result (seven edits, before 2e) was run through a real parser on the device:
  shipped and patched both parsed OK. `node --check` on the final file is in the check list.
* The saved baseline `globalheader.umd.js` (166,301 B) was searched and finds all eight old
  strings on the expected lines (1a/1b line 42, 1c line 47, 2a–2e line 1).

## State

Nothing was deployed; apple.com is untouched. The patch exists only as a substitution note —
no rebuilt bundle could be written on this device (Python blocked by Lockdown Mode, JS engine
has no `fs`).

Published at <https://github.com/EndsWithIn/apple-header-a11y> (branch `main`): this doc,
`README.md`, the patch note, `globalheader.umd.js`, both patched bundles, the parse probe and
`apple-header-a11y-work-summary-2026-12-08.pdf` (a two-page PDF summary of the work).
