import crypto from "node:crypto";
import { syncBuiltinESMExports } from "node:module";

// The table imports entropy and wall time directly. Fix those inputs in the test process only.
let seed = 7107;
function next() {
  seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
  return seed;
}
crypto.randomInt = limit => Math.floor(next() / 4294967296 * limit);
crypto.randomBytes = count => Buffer.from(Array.from({length: count}, () => next() >>> 24));
syncBuiltinESMExports();
const RealDate = Date;
globalThis.Date = class extends RealDate {
  constructor(...args) { super(...(args.length ? args : ["2026-12-01T00:00:00Z"])); }
};
