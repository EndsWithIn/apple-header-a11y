// Parse control for the two bundles, driven by webpack's own parser.
// The UMD wrapper needs a DOM, so a runtime throw is expected and proves the
// file parsed; a SyntaxError is thrown at load time before any code runs.
const orig = require("./globalheader.umd.js");
const patched = require("./globalheader.a11y-fixed.js");
console.log(JSON.stringify([orig, patched]));
