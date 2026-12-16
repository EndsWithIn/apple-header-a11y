"""Write a JS harness that syntax-checks both header bundles on the app's engine.

`new Function(src)` parses the source and never runs it, so this is a real
parser verdict rather than a bracket count (the bundle contains regex literals
that a naive scanner mis-reads).
"""
import json

a = open("globalheader.umd.js", encoding="utf-8").read()
b = open("globalheader.a11y-fixed.js", encoding="utf-8").read()
c = open("globalheader.a11y-fixed2.js", encoding="utf-8").read()

harness = """
const files = %s;
const out = [];
for (const [k, src] of Object.entries(files)) {
  const t0 = Date.now();
  try {
    new Function(src);
    out.push({ file: k, bytes: src.length, result: "parsed OK", ms: Date.now() - t0 });
  } catch (e) {
    out.push({ file: k, bytes: src.length, result: "SYNTAX ERROR",
               name: e && e.name, message: String((e && e.message) || e).slice(0, 300) });
  }
}
console.log(JSON.stringify(out, null, 1));
""" % json.dumps({"orig": a, "patched": b, "guarded": c})

open("parse_check_generated.js", "w", encoding="utf-8").write(harness)
print("wrote parse_check_generated.js", len(harness), "bytes")
