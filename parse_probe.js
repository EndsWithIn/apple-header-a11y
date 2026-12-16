// Parse-and-run control for the two bundles. The UMD header needs a DOM, so a
// runtime throw is expected and means the file parsed; a syntax error is reported
// by the bundler before anything runs.
import origUrl from "./globalheader.umd.js";
import patchedUrl from "./globalheader.a11y-fixed.js";

async function probe(label, url) {
  try {
    await import(/* webpackIgnore: true */ url);
    return { label, outcome: "evaluated without throwing (unexpected for a DOM bundle)" };
  } catch (e) {
    return {
      label,
      outcome: "threw at runtime",
      name: e && e.name,
      message: String((e && e.message) || e).slice(0, 160),
    };
  }
}

const results = [];
results.push(await probe("orig", origUrl));
results.push(await probe("patched", patchedUrl));
console.log(JSON.stringify(results, null, 1));
