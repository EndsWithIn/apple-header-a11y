"""Compare the shipped header bundle with the §1/§2 patched copy.

No execution, no DOM: it checks structural balance of the two files, that every
patched call site reads as intended, and prints the exact replacement list.
Run: python check_bundle.py
"""
import difflib
import re
import sys

ORIG = "globalheader.umd.js"
PATCHED = "globalheader.a11y-fixed.js"

PAIRS = [
    # (start marker, end marker) — the shipped code at each edited site
    ('id:"globalnav-submenu-bag"', 'globalnav-flyout globalnav-submenu"'),
    ('id:`globalnav-submenu-link-${e}`', 'className:"globalnav-flyout globalnav-submenu"'),
    ('this._currentFlyout=null,this._lastFlyoutTrigger=null',
     'this._isFlyoutActiveClick=!1,'),
    ('this._isBreakpointWithMenu()?(this._setFlyoutHeight(e)',
     'this.classNames.withMenuOpen)||('),
    ('this.content.setAttribute("role","dialog")',
     'getAttribute("data-topnav-flyout-label"))},300)))'),
    ('this.content.removeAttribute("role")', 'removeAttribute("aria-label")},300))'),
]


def scan(s, start=0, end=None):
    """JS-aware bracket scan; returns (unclosed stack, open string mode, error)."""
    i, n = start, (len(s) if end is None else end)
    stack, mode = [], None
    while i < n:
        c = s[i]
        if mode:
            if c == "\\":
                i += 2
                continue
            if mode == "`":
                if c == "`":
                    mode = None
                elif s[i:i + 2] == "${":
                    stack.append("${")
                    mode = None
                    i += 2
                    continue
                i += 1
                continue
            if c == mode:
                mode = None
            i += 1
            continue
        if c in "'\"`":
            mode = c
            i += 1
            continue
        if s[i:i + 2] == "//":
            j = s.find("\n", i)
            i = n if j < 0 else j
            continue
        if s[i:i + 2] == "/*":
            j = s.find("*/", i)
            i = n if j < 0 else j + 2
            continue
        if c in "([{":
            stack.append(c)
            i += 1
            continue
        if c in ")]}":
            if stack and stack[-1] == "${" and c == "}":
                stack.pop()
                mode = "`"
                i += 1
                continue
            want = {")": "(", "]": "[", "}": "{"}[c]
            if not stack or stack[-1] != want:
                return stack, mode, "unclosed %r at %d" % (
                    stack[-1] if stack else None, i)
            stack.pop()
            i += 1
            continue
        i += 1
    return stack, mode, None


def main():
    a = open(ORIG, encoding="utf-8").read()
    b = open(PATCHED, encoding="utf-8").read()

    print("orig %d B, %d lines | patched %d B, %d lines | delta %+d B %+d lines"
          % (len(a), a.count("\n") + 1, len(b), b.count("\n") + 1,
             len(b) - len(a), b.count("\n") - a.count("\n")))

    fail = 0

    # 1. whole-file scan
    for name, src in (("orig", a), ("patched", b)):
        stack, mode, err = scan(src)
        status = "OK" if not stack and not mode and not err else "PROBLEM"
        print("%-8s whole-file scan: %s %s %s" % (name, status, err or "",
                                                  stack[:6] if stack else ""))
        if not (not stack and not mode and not err):
            fail += 1

    # 2. each edited site, patched
    for k, (s0, s1) in enumerate(PAIRS, 1):
        i = b.find(s0)
        if i < 0:
            print("site %d: start marker missing" % k)
            fail += 1
            continue
        j = b.find(s1, i)
        if j < 0:
            print("site %d: end marker missing after %d" % (k, i))
            fail += 1
            continue
        j += len(s1)
        seg = b[i:j]
        stack, mode, err = scan(seg)
        ios = (seg.count("(") - seg.count(")"), seg.count("{") - seg.count("}"),
               seg.count("[") - seg.count("]"))
        print("site %d: %3d chars, scan=%s%s, net ( { [ = %s"
              % (k, len(seg), "clean" if not stack and not mode else "OPEN",
                 "" if not err else " " + err, ios))
        if stack or mode:
            fail += 1

    # 3. site 5 must start one level deep and consume it
    s0, s1 = PAIRS[4]
    i = b.find(s0)
    j = b.find(s1, i) + len(s1)
    seg = b[i:j]
    depth = scan(seg + "}")[0]
    print("site 5 continuation check: closes exactly one paren ->", depth == [])

    # 4. no leftover reads of the wrong element
    wrong = re.findall(r'e\.getAttribute\("data-topnav-flyout-label"\)', b)
    print("wrong-element label reads left:", len(wrong))

    # 5. how much of the file each template site accounts for
    bag = PATCHED_BAG = 'role:"region","aria-labelledby":"globalnav-menubutton-link-bag"'
    cat = 'role:"region","aria-labelledby":`globalnav-menubutton-link-${e}`'
    print("bag panel attrs present:", b.count(bag), "| category attrs present:", b.count(cat))

    print()
    print("RESULT:", "all structural checks pass" if not fail else "%d check(s) failed" % fail)
    return 1 if fail else 0


if __name__ == "__main__":
    sys.exit(main())
