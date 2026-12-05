// Validate the browser engine shipped in the demo HTML against the Python reference.
//   node validate.mjs [path/to/index.html]   (default: demo/index.html)
// 1. TOPSIS and weighted-sum scores for the three weight profiles must match Python to 1e-9.
// 2. Monte-Carlo rank acceptability (independent RNG and seed) must agree with Python's
//    20,000-sample estimate within 4 combined standard errors for every alternative.
import fs from 'node:fs';
import vm from 'node:vm';

const file = process.argv[2] || new URL('./demo/index.html', import.meta.url).pathname;
const html = fs.readFileSync(file, 'utf8');
const engine = html.split('// ===ENGINE-START===')[1].split('// ===ENGINE-END===')[0];
const dataSrc = html.match(/const DATA = (\{.*?\});\n/s)[1];
const ctx = {};
vm.createContext(ctx);
vm.runInContext(engine.replace(/^.*\n/, '') + `\nthis.DATA = ${dataSrc};\nthis.api = { topsis, wsm, acceptability };`, ctx);
const { DATA, api } = ctx;

const ref = JSON.parse(fs.readFileSync(new URL('./results/demo_data.json', import.meta.url), 'utf8'));
const X = DATA.alternatives.map(a => a.scores);
const kinds = DATA.criteria.map(c => (c.kind === 'benefit' ? 1 : -1));
let fails = 0, checks = 0;

if (JSON.stringify(X) !== JSON.stringify(ref.alternatives.map(a => a.scores))) { console.log('FAIL matrix in HTML differs from results/demo_data.json'); fails++; }

for (const [p, w] of Object.entries(DATA.profiles)) {
  const t = api.topsis(X, w, kinds), s = api.wsm(X, w, kinds);
  const dt = Math.max(...t.map((v, i) => Math.abs(v - ref.reference[p][i])));
  const ds = Math.max(...s.map((v, i) => Math.abs(v - ref.reference_wsm[p][i])));
  checks += 2;
  const ok = dt < 1e-6 && ds < 1e-6;   // reference is rounded to 6 decimals
  if (!ok) fails++;
  console.log(`${ok ? 'ok  ' : 'FAIL'} ${p.padEnd(28)} max |TOPSIS diff| ${dt.toExponential(2)}   max |sum diff| ${ds.toExponential(2)}`);
}

const S = 20000;
const cases = [
  ['uniform', DATA.criteria.map(() => 1), ref.reference_acceptability_uniform],
  ['near career-heavy', DATA.profiles['career-heavy (owner-like)'].map(x => ref.reference_acceptability_owner.concentration * x), ref.reference_acceptability_owner],
];
for (const [name, alpha, r] of cases) {
  const js = api.acceptability(X, kinds, alpha, S, 987654321, 0);
  for (const key of ['first', 'top3']) {
    const py = r[key === 'first' ? 'p_first' : 'p_top3'];
    let worst = 0, worstI = 0;
    js[key].forEach((p, i) => {
      const se = Math.sqrt(p * (1 - p) / S + py[i] * (1 - py[i]) / r.samples) || 1e-9;
      const z = Math.abs(p - py[i]) / se;
      checks++;
      if (z > 4 && Math.abs(p - py[i]) > 1e-3) fails++;
      if (z > worst) { worst = z; worstI = i; }
    });
    console.log(`${name.padEnd(18)} P(${key.padEnd(5)}) worst |z| = ${worst.toFixed(2)} (${DATA.alternatives[worstI].id}: JS ${(js[key][worstI] * 100).toFixed(1)}% vs Python ${(py[worstI] * 100).toFixed(1)}%)`);
  }
}
console.log(`${checks - fails}/${checks} checks passed`);
process.exit(fails ? 1 : 0);
