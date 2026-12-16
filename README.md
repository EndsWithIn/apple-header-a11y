# apple.com header keyboard-accessibility audit — index

One pointer, four artefacts. Target <https://www.apple.com/> (home page, US English),
audited 2026-12-08 against `globalheader.umd.js` (166,301 B, 91 lines, minified).

| Read this | For |
|---|---|
| `apple-header-keyboard-a11y-findings-2026-12-08.md` | the four defects, live measurements, residuals, state |
| `globalheader-a11y-patch-all-2026-12-08.md` | the eight substitutions (1a–1c, 2a–2d, 2e): offsets, exact strings, apply commands, checks, baseline fingerprint |
| `globalheader.umd.js` | the shipped baseline bundle the offsets refer to (166,301 B, FNV-1a 32-bit `cc901dc0`) |
| `apple-header-a11y-work-summary-2026-12-08.pdf` | two-page PDF summary of the whole piece of work (scope, defects, measurements, patch, verification, publication, state) |

Project `nav-a11y-bundle-check` holds copies of both docs plus the patched bundles
(`globalheader.a11y-fixed.js`, `globalheader.a11y-fixed2.js`) and the parser probe.

Cross-references: the patch note's header names the findings doc as its companion (findings,
measurements, residuals) and the findings doc names the patch note for the edits. Both docs
carry the same date and the same bundle figures (166,301 B, 91 lines, fingerprint
`cc901dc0`), so a size or fingerprint mismatch means the bundle changed upstream.

Nothing was deployed; apple.com is untouched.

## See also

Public copy of this repository: <https://github.com/EndsWithIn/apple-header-a11y>
(`main`, README.md first, plus the same docs, baseline and patched bundles).
To check out or pull it elsewhere:

```sh
git clone git@github.com:EndsWithIn/apple-header-a11y.git
```
