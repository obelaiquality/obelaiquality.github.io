// Data check for the hub: every number has a known evidence class and a source,
// every image exists, and every project has a hero, a status and a not-done list.
import { existsSync, readFileSync } from 'node:fs';
import { projects, classes } from '../src/data/projects.mjs';

const ok = new Set(classes.map((c) => c.id));
const errors = [];
for (const p of projects) {
  const where = `projects.${p.id}`;
  for (const k of ['title', 'kind', 'tagline', 'status', 'hero', 'heroAlt']) if (!p[k]) errors.push(`${where}: missing ${k}`);
  if (!p.notYet?.length) errors.push(`${where}: empty notYet`);
  if (!p.numbers?.length) errors.push(`${where}: no numbers`);
  for (const n of p.numbers || []) {
    if (!ok.has(n.cls)) errors.push(`${where}: unknown class "${n.cls}" on "${n.label}"`);
    if (!n.source) errors.push(`${where}: no source on "${n.label}"`);
  }
  for (const f of [p.hero, ...(p.gallery || []).map((g) => g.file)]) {
    const u = new URL(`../src/assets/work/${p.id}/${f}`, import.meta.url);
    if (!existsSync(u)) { errors.push(`${where}: missing image ${f}`); continue; }
    // Image metadata can carry local paths (a Blender render keeps its .blend path in a PNG text chunk).
    const raw = readFileSync(u).toString('latin1');
    if (/\/Users\/|\/home\/|[A-Z]:\\Users|\.blend\b/.test(raw)) errors.push(`${where}: ${f} carries a local path in its metadata`);
  }
  for (const l of p.links || []) if (!/^https:\/\//.test(l.href)) errors.push(`${where}: link is not https: ${l.href}`);
  if (p.repo && !/^https:\/\/github\.com\/obelaiquality\//.test(p.repo)) errors.push(`${where}: repo is not an obelaiquality GitHub URL: ${p.repo}`);
}
if (errors.length) { console.error(errors.join('\n')); process.exit(1); }
console.log(`check-site: ${projects.length} projects, ${projects.reduce((a, p) => a + p.numbers.length, 0)} numbers, all classes, sources and images present, no paths in image metadata`);
