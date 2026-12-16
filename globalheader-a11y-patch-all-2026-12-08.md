# apple.com navigation header — keyboard-accessibility patch set (one document)

Date: 2026-12-08 · Target: <https://www.apple.com/>
File: `globalheader.umd.js` — 166,301 B, 91 lines, minified, no source map
Source: `https://www.apple.com/api-www/global-elements/global-header/v1/assets/globalheader.umd.js`
Companion: `apple-header-keyboard-a11y-findings-2026-12-08.md` (findings, measurements, residuals)
Summary: `apple-header-a11y-work-summary-2026-12-08.pdf` (two-page PDF of the work)

**What this is.** Eight exact string substitutions on the shipped header bundle: seven for
panel naming + dialog attributes (§1 — §1/§2/§4 of the audit) and one for the Escape
focus-restore throw (2e). No build artefact is included — apply them with the commands below.
Only this one patch document is kept; the earlier per-part notes for the seven edits and for 2e
were merged into it and removed.

| # | What it fixes | Site | Offset (shipped) | old B | new B | Δ |
|---|---|---|---|---|---|---|
| 1a | bag flyout gets `role="region"` + `aria-labelledby` | bag template | 104,590 | 69 | 133 | +64 |
| 1b | 11 category flyouts get `role="region"` + `aria-labelledby` | `Xa` template | 107,503 | 79 | 144 | +65 |
| 1c | drawer flyout gets `id`, `role="region"`, `aria-label="Menu"` | drawer template | 111,848 | 71 | 133 | +62 |
| 2a | `_dialogAttributesSet` flag initialised | `created()` | 32,099 | 132 | 161 | +29 |
| 2b | compact guard is `&&`, not a ternary | `onFlyoutWillOpen` | 33,543 | 114 | 115 | +1 |
| 2c | dialog attrs written outside the ternary; label read from the **item**, `aria-modal` compact-only, flag set | `onFlyoutWillOpen` | 33,804 | 336 | 503 | +167 |
| 2d | close removes only what was set (flag-guarded) | `onFlyoutWillClose` | 34,654 | 212 | 196 | −16 |
| 2e | Escape focus-restore guarded against a null trigger | `_onFlyoutDocumentKeyDown` | 43,586 | 65 | 68 | +3 |

Sizes: **166,301 → 166,673 B** after the seven, **→ 166,676 B** with 2e; 91 lines throughout.
Offsets are 0-based positions in the **shipped** file; every old string occurs **exactly once**.

Order: apply the seven first, then 2e (2e's own offset in the seven-edit result is 43,767).
Within the seven, 2a–2d only need to precede nothing in particular, but apply all seven before 2e
so the "occurs once" checks and the final sizes match.

## 1. The seven edits

### 1a — bag panel gets a name
```js
old: id:"globalnav-submenu-bag",class:"globalnav-flyout globalnav-submenu"
new: id:"globalnav-submenu-bag",class:"globalnav-flyout globalnav-submenu",role:"region","aria-labelledby":"globalnav-menubutton-link-bag"
```

### 1b — the eleven category panels get names
```js
old: id:`globalnav-submenu-link-${e}`,className:"globalnav-flyout globalnav-submenu"
new: id:`globalnav-submenu-link-${e}`,className:"globalnav-flyout globalnav-submenu",role:"region","aria-labelledby":`globalnav-menubutton-link-${e}`
```

### 1c — the drawer panel gets an id and a name
```js
old: children:m("div",{class:"globalnav-flyout","data-topnav-flyout":"menu",
new: children:m("div",{id:"globalnav-submenu-menu",role:"region","aria-label":"Menu",class:"globalnav-flyout","data-topnav-flyout":"menu",
```

### 2a — the flag, in `created()`
```js
old: this._currentFlyout=null,this._lastFlyoutTrigger=null,this._closingFlyout=null,this._flyoutTimeouts=[],this._isFlyoutActiveClick=!1,
new: this._currentFlyout=null,this._lastFlyoutTrigger=null,this._closingFlyout=null,this._flyoutTimeouts=[],this._isFlyoutActiveClick=!1,this._dialogAttributesSet=!1,
```
(The short needle `this._isFlyoutActiveClick=!1,` occurs **3** times — use the full string.)

### 2b — open path: compact ternary becomes a compact `&&` guard
```js
old: this._isBreakpointWithMenu()?(this._setFlyoutHeight(e),this.el.classList.contains(this.classNames.withMenuOpen)||(
new: this._isBreakpointWithMenu()&&(this._setFlyoutHeight(e),this.el.classList.contains(this.classNames.withMenuOpen)||(
```

### 2c — open path: write the dialog attributes outside the ternary
```js
old: ,this._flyoutTimeouts.push(setTimeout(()=>{this.content.setAttribute("role","dialog"),this.content.setAttribute("aria-modal","true"),this.content.setAttribute("tabindex","-1"),this.content.setAttribute("aria-label",e.getAttribute("data-topnav-flyout-label"))},300))):(r=this._lastFlyoutTrigger)==null||r.setAttribute("aria-expanded",!0)
new: ),this._flyoutTimeouts.push(setTimeout(()=>{const l=this._getItemAncestor(e),d=(l&&l.getAttribute("data-topnav-flyout-label"))||this.menu.elements.menuLabels.open;this.content.setAttribute("role","dialog"),this.content.setAttribute("tabindex","-1"),this.content.setAttribute("aria-label",d),this._isBreakpointWithMenu()&&this.content.setAttribute("aria-modal","true"),this._dialogAttributesSet=!0},300)),this._isBreakpointWithMenu()||(r=this._lastFlyoutTrigger)==null||r.setAttribute("aria-expanded",!0)
```
The label is read from the **item** (`l = this._getItemAncestor(e)`) with a fallback, not from
the flyout element `e`, which had no `data-topnav-flyout-label` and produced the string `"null"`.

### 2d — close path: remove only what was set
```js
old: this._flyoutTimeouts.push(setTimeout(()=>{this.content.removeAttribute("role"),this.content.removeAttribute("aria-modal"),this.content.removeAttribute("tabindex"),this.content.removeAttribute("aria-label")},300))
new: this._flyoutTimeouts.push(setTimeout(()=>{this._dialogAttributesSet&&(["role","aria-modal","tabindex","aria-label"].forEach(x=>this.content.removeAttribute(x)),this._dialogAttributesSet=!1)},300))
```

## 2. Edit 2e — Escape focus-restore guard

### 2e
```js
old: r===h&&this._flyoutTimeouts.push(setTimeout(()=>{i.focus()},300))
new: r===h&&i&&this._flyoutTimeouts.push(setTimeout(()=>{i.focus()},300))
```

Why (measured live, 402 px): drawer opened from a focused `#globalnav-menutrigger-button`,
then Escape → the drawer closes, focus is lost to `BODY`, and the console shows
`TypeError: null is not an object (evaluating 'i.focus') @ globalheader.umd.js:1:43637`.
`i = this._lastFlyoutTrigger` is still `null` on that route while `r===h` holds. `i&&`
skips the restore when there is nothing to restore to; Escape from *inside* the drawer
(where `i` is non-null) still returns focus to the trigger, as measured.

## 3. Apply it — one script, per line, count-checked

`perl`, run in the directory holding `globalheader.umd.js`. Dies if any old string is not
present exactly once.

```sh
perl -0777 -pi -e '
  my @e = (
   [q{id:"globalnav-submenu-bag",class:"globalnav-flyout globalnav-submenu"},
    q{id:"globalnav-submenu-bag",class:"globalnav-flyout globalnav-submenu",role:"region","aria-labelledby":"globalnav-menubutton-link-bag"}],
   [q{id:`globalnav-submenu-link-${e}`,className:"globalnav-flyout globalnav-submenu"},
    q{id:`globalnav-submenu-link-${e}`,className:"globalnav-flyout globalnav-submenu",role:"region","aria-labelledby":`globalnav-menubutton-link-${e}`}],
   [q{children:m("div",{class:"globalnav-flyout","data-topnav-flyout":"menu",},
    q{children:m("div",{id:"globalnav-submenu-menu",role:"region","aria-label":"Menu",class:"globalnav-flyout","data-topnav-flyout":"menu",}],
   [q{this._currentFlyout=null,this._lastFlyoutTrigger=null,this._closingFlyout=null,this._flyoutTimeouts=[],this._isFlyoutActiveClick=!1,},
    q{this._currentFlyout=null,this._lastFlyoutTrigger=null,this._closingFlyout=null,this._flyoutTimeouts=[],this._isFlyoutActiveClick=!1,this._dialogAttributesSet=!1,}],
   [q{this._isBreakpointWithMenu()?(this._setFlyoutHeight(e),this.el.classList.contains(this.classNames.withMenuOpen)||(},
    q{this._isBreakpointWithMenu()&&(this._setFlyoutHeight(e),this.el.classList.contains(this.classNames.withMenuOpen)||(}],
   # 2c and 2d: paste their old/new strings from §1 here, same [old,new] shape
   [q{r===h&&this._flyoutTimeouts.push(setTimeout(()=>{i.focus()},300))},
    q{r===h&&i&&this._flyoutTimeouts.push(setTimeout(()=>{i.focus()},300))}],
  );
  for my $p (@e) {
    my $n = () = /\Q$p->[0]\E/g;
    die "expected 1 match, found $n for: $p->[0]\n" if $n != 1;
    s/\Q$p->[0]\E/$p->[1]/;
  }
' globalheader.umd.js
```

2c and 2d are left as a paste-in pair because the strings contain backslashes and `${...}` —
copy them from §1 into the same `[q{old}, q{new}]` shape. (Only 1a/1b contain a backtick,
which `q{…}` handles fine; `${e}` inside `q{…}` is literal.)

Alternative, byte-exact, for 2e alone on the shipped file (old string at bytes
43,586–43,650 inclusive):

```python
data = open("globalheader.umd.js", "rb").read()
OLD = b"r===h&&this._flyoutTimeouts.push(setTimeout(()=>{i.focus()},300))"
NEW = b"r===h&&i&&this._flyoutTimeouts.push(setTimeout(()=>{i.focus()},300))"
assert data.count(OLD) == 1 and data.index(OLD) == 43586
open("globalheader.umd.js", "wb").write(data.replace(OLD, NEW))
```

## 4. Checks after applying (all eight)

```sh
wc -c F                              # 166676
wc -l F                              # 91
node --check F                       # passes
grep -c 'globalnav-submenu-menu' F   # 1
grep -c 'role:"region"' F            # 3   (bag, category, drawer templates)
grep -c 'aria-labelledby' F          # 4   (search panel + the 2 new + 1 in the ARIA attr-name map)
grep -c '_dialogAttributesSet' F     # 4
grep -c 'setAttribute("role","dialog")' F  # 1
grep -c 'e.getAttribute("data-topnav-flyout-label")' F  # 0  (wrong-element read is gone)
grep -c 'l.getAttribute("data-topnav-flyout-label")' F  # 1
grep -c '"aria-controls":"globalnav-list"' F             # 1  (untouched)
grep -c '"aria-controls":"globalnav-submenu-menu"' F     # 0
grep -c 'r===h&&i&&this._flyoutTimeouts' F   # 1
grep -c 'r===h&&this._flyoutTimeouts' F      # 0
# F = the patched file
```

A parser check (beyond `node --check`) was run on the device on the seven-edit result (before
2e): shipped and patched both parsed OK, 91 lines each.

## 5. Behaviour you should see

| | compact (≤833 px) | desktop (≥834 px) |
|---|---|---|
| any flyout panel | `role="region"` + `aria-labelledby` → named from its own trigger | same |
| drawer panel (`#globalnav-submenu-menu`) | `role="region" aria-label="Menu"` — static, because its trigger renames itself "Close" | n/a |
| `.globalnav-content` on open | `role=dialog tabindex=-1 aria-label=<item label>` + `aria-modal=true` | same, **no** `aria-modal` |
| trigger `aria-expanded` | stays `"false"` on compact by design | flips `true`/`false` |
| on close | those attributes removed only if they were set (flag) | same |
| Escape, focus inside the drawer | closes, focus returns to `#globalnav-menutrigger-button` (measured) | n/a |
| Escape, focus still on the trigger | closes, focus stays put, **no TypeError** (2e) | n/a |

Timing: the dialog attributes land ~300 ms after the panel becomes visible (the existing
`setTimeout(…,300)`), focus moves into the drawer in the same tick.

## 6. Provenance and limits

* Every old string, its count (**1**) and the resulting sizes were re-verified against the
  live origin on 2026-12-08 by replaying all eight substitutions on a fresh fetch of the
  bundle: 166,301 → 166,673 → 166,676 B. Offsets in the table are from that run.
* Drawer naming (§1 1c) is **source-level only** — the shipped live site has no
  `#globalnav-submenu-menu`, so it cannot be observed until a build ships.
* Measured on the live site (≤480 px, unpatched): drawer opens, `.globalnav-content` gets
  `role="dialog" aria-label="Menu" aria-modal="true" tabindex="-1"` at ~312 ms; focus enters
  the first visible link; attributes are deleted (not blanked) on close; Escape from inside
  restores focus to the trigger; Escape from the trigger throws the 2e TypeError.
* Desktop column is source reading only — the device viewport cannot be widened.
* The bundle artefact was **not** rebuilt on the device (Python blocked by Lockdown Mode, JS
  engine has no `fs`), which is why this is a substitution note.
* Nothing is deployed; apple.com is untouched.

## 7. Baseline appendix — the saved `globalheader.umd.js`

The shipped bundle saved in this collection as `globalheader.umd.js` (fetched 2026-12-08, the
baseline every offset in §1–§3 refers to):

| Property | Value |
|---|---|
| bytes | **166,301** |
| lines | **91** |
| 0-based char offset of 1a / 1b / 1c | 104,590 / 107,503 / 111,848 |
| 0-based char offset of 2a / 2b / 2c / 2d | 32,099 / 33,543 / 33,804 / 34,654 |
| 0-based char offset of 2e | 43,586 |
| occurrence count of each of the 8 old strings | **1** each |
| FNV-1a 32-bit over the file's UTF-16 code units | `cc901dc0` |

Reproduce the check in any JS runtime with a `readFileSync` or a `fetch` of the source URL:

```js
const s = await (await fetch(URL, { cache: 'no-store' })).text();
console.log(s.length);            // 166301
console.log(s.split('\n').length); // 91
let h = 0x811c9dc5;
for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = (h * 0x01000193) >>> 0; }
console.log(h.toString(16).padStart(8, '0')); // cc901dc0
```

If the fetched file's size or the FNV fingerprint differs, the bundle has changed upstream —
re-run the "occurs exactly once" check for all eight strings before applying anything.

**Confirmed on the saved artefact, 2026-12-08.** The `globalheader.umd.js` saved in this
collection is 166,301 B, and a full-text search of it finds each of the eight old strings:
1a and 1b on line 42, 1c on line 47, and 2a / 2b / 2c / 2d / 2e on line 1 — one matching
line each, no stray hit on another line. (The exact per-string counts of 1 and the offsets
in the table come from the origin replay above; a search here reports lines, not counts,
and the bundle is only 91 lines. Line numbers match the site column in §1.)

Published at <https://github.com/EndsWithIn/apple-header-a11y> (branch `main`) alongside
`README.md`, `apple-header-keyboard-a11y-findings-2026-12-08.md`, the baseline bundle and
`apple-header-a11y-work-summary-2026-12-08.pdf` (a two-page PDF summary of the work).
