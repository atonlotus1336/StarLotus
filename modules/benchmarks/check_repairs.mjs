// Independent implementation of the arithmetic checks. No Python, model, or eval.
// Run with Node 20+ against the bundled captures. Inputs never become JS code.
import { readFileSync } from "node:fs";
import { createHash } from "node:crypto";
import assert from "node:assert/strict";

const file = name => readFileSync(new URL(name, import.meta.url), "utf8");
const projects = JSON.parse(file("repair_cases.json"));
const arms = ["source", "keyword", "behavior", "one"];
const models = {qwen: "qwen3:1.7b", gemma: "gemma3:4b"};
const operations = new Map([
  ["+", (a,b) => a+b], ["-", (a,b) => a-b], ["*", (a,b) => a*b],
  ["//", (a,b) => Math.floor(a/b)], ["%", (a,b) => a-b*Math.floor(a/b)],
  [">", (a,b) => a>b], [">=", (a,b) => a>=b], ["<", (a,b) => a<b],
  ["<=", (a,b) => a<=b], ["==", (a,b) => a===b], ["!=", (a,b) => a!==b],
]);
const prec = op => (op === "*" || op === "//" || op === "%") ? 3 :
                   (op === "+" || op === "-") ? 2 : operations.has(op) ? 1 : 0;

// Parse the restricted language separately from Python's AST implementation.
function parse(text, arg) {
  if (typeof text !== "string" || !text.length || text.length > 128) throw Error("length");
  const tokens = text.match(/[a-z_][a-z_0-9]*|\d+(?:_\d+)*|<=|>=|!=|==|\/\/|[^ ]/g) ?? [];
  let cursor = 0;
  function read(min) {
    const t = tokens[cursor++];
    let left;
    if (t === arg) left = x => x;
    else if (/^(0|[1-9]\d*(?:_\d+)*)$/.test(t)) {
      const n = Number(t.replaceAll("_", ""));
      if (n > 1e6) throw Error("constant");
      left = () => n;
    } else if (t === "(") {
      left = read(1);
      if (tokens[cursor++] !== ")") throw Error("closing parenthesis");
    } else if (t === "-") {
      const operand = read(4);
      left = x => -operand(x);
    } else throw Error("operand");
    while (prec(tokens[cursor]) >= min) {
      const op = tokens[cursor++];
      const f = operations.get(op), a = left, b = read(prec(op)+1);
      left = x => {
        const v = a(x), w = b(x);
        if (!Number.isSafeInteger(v) || !Number.isSafeInteger(w)) throw Error("integer operands");
        const y = f(v,w);
        if (Math.abs(y) > 1e12 || Number.isNaN(y)) throw Error("arithmetic");
        return y;
      };
      if (prec(op) === 1) break;
    }
    return left;
  }
  const expr = read(1);
  if (cursor !== tokens.length) throw Error("extra tokens");
  return expr;
}

function test(row, target, funcs) {
  if (row.stop !== "stop" || row.ms > 120000 || row.inputs+row.outputs > 2048) return "incomplete";
  try {
    const edit = JSON.parse(row.answer);
    const location = funcs.find(f => f.name === edit.function && f.file === edit.file);
    if (!location || Object.keys(edit).sort().join() !== "expression,file,function") return "invalid";
    const candidate = parse(edit.expression, location.arg);
    for (const f of funcs) {
      const current = f === location ? candidate : parse(f === target ? f.broken : f.reference, f.arg);
      if (!f.checks.every(([x,y]) => current(x) === y)) return "failed";
    }
    // Extra diagnostic, outside the original score. Probe only the edited function.
    const expected = parse(target.reference, target.arg);
    for (let x = target.arg === "temp" ? -100 : 0; x <= 10000; ++x) {
      if (target.arg === "record" && x === 0) continue;
      try {
        if (expected(x) !== candidate(x)) return "overfit";
      } catch { return "overfit"; }
    }
    return "passed";
  } catch { return "invalid"; }
}

assert.equal(parse("(n + 7) // 8", "n")(9), 2);
assert.equal(parse("n % 8", "n")(-1), 7);
assert.throws(() => parse("someCall(n)", "n"));
const expectedHashes = {
  qwen: "9ab145670c04b58640ed984882404c0bc84f6d0a8988ca6736c64dc351ffed39",
  gemma: "d8075e58668153d7d47d674f0c866d266461356ed414a16aa694b2a36aee40d3",
};
const python = process.argv[2] ? JSON.parse(readFileSync(process.argv[2], "utf8")) : null;
if (python) assert.deepEqual(python.map(x => x.model), Object.values(models));
const retryText = file("repair-retries.jsonl").replaceAll("\r\n", "\n");
assert.equal(createHash("sha256").update(retryText).digest("hex"),
  "0a3eca91f57b91fed2decc83b678fdcd602fcc39ec085deb5ad8e92c6093cd27");
const retries = retryText.trimEnd().split("\n").map(line => JSON.parse(line));
const key = row => [row.model, row.case, row.arm].join("/");
const remaining = new Map(retries.map(row => [key(row), row]));
assert.equal(remaining.size, 71);
assert.equal(retries.length, 71);
for (const [short, model] of Object.entries(models)) {
  const raw = file("repair-"+short+".jsonl").replaceAll("\r\n", "\n");
  assert.equal(createHash("sha256").update(raw).digest("hex"), expectedHashes[short]);
  const [header,...rows] = raw.trimEnd().split("\n").map(line => JSON.parse(line));
  assert.equal(header.model, model);
  const passed = Object.fromEntries(arms.map(arm => [arm, []]));
  const recovered = Object.fromEntries(arms.map(arm => [arm, []]));
  const overfit = [];
  let i = 0;
  for (const {project, functions} of projects) {
    for (const f of functions) {
      const ref = parse(f.reference, f.arg);
      assert(f.checks.every(([x,y]) => ref(x) === y));
      if (!f.broken) continue;
      const buggy = parse(f.broken, f.arg);
      const failures = f.checks.flatMap(([x,y], j) => buggy(x) === y ? [] : [f.name+"."+j]);
      assert(failures.length > 0 && failures.length < f.checks.length);
      for (let j = 0; j < 4; j++) {
        const row = rows[4*i+j];
        assert.equal(row.case, project+"/"+f.name);
        assert.equal(row.arm, arms[(i+j)%4]);
        assert.deepEqual(row.before, failures);
        const result = test(row, f, functions);
        if (["passed", "overfit"].includes(result)) passed[row.arm].push(row.case);
        if (result === "overfit") overfit.push([row.arm, row.case]);
        const id = key({...row, model});
        if (remaining.has(id)) {
          const retry = remaining.get(id);
          remaining.delete(id);
          assert.equal(result, "failed");
          const next = test(retry, f, functions);
          if (["passed", "overfit"].includes(next)) recovered[row.arm].push(row.case);
          if (next === "overfit") overfit.push([row.arm, row.case, "retry"]);
        }
      }
      ++i;
    }
  }
  assert.equal(i, 12);
  assert.equal(rows.length, 4*i);
  if (python) {
    const report = python.find(r => r.model === model);
    for (const arm of arms) {
      assert.deepEqual(report.scores[arm].passed, passed[arm]);
      assert.deepEqual(report.follow_up[arm].recovered, recovered[arm]);
    }
  }
  console.log(JSON.stringify({model, passed, recovered, overfit}));
}
assert.equal(remaining.size, 0);
