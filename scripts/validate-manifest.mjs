#!/usr/bin/env node
// Validates src/data/manifest.json and src/data/credits.json.
//   node scripts/validate-manifest.mjs                       -> errors fail, missing checksums only warn
//   node scripts/validate-manifest.mjs --strict-checksums    -> missing sha256 / size also fail (use before a release)
import { readFileSync, existsSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const read = (p) => JSON.parse(readFileSync(join(root, p), 'utf8'));
const strict = process.argv.includes('--strict-checksums');

const m = read('src/data/manifest.json');
const credits = read('src/data/credits.json');
const errors = [];
const warnings = [];
const err = (s) => errors.push(s);

const LANGS = ['en', 'pt-br'];
const ids = (xs) => xs.map((x) => x.id);
const dup = (xs) => xs.filter((x, i) => xs.indexOf(x) !== i);

if (!/^https:\/\//.test(m.base_url ?? '')) err('base_url must be an https URL');
if (!m.release) err('release is empty');

for (const d of dup(ids(m.categories))) err(`duplicate category id "${d}"`);
for (const d of dup(ids(m.families))) err(`duplicate family id "${d}"`);

const famIds = new Set(ids(m.families));
const used = new Set();
for (const c of m.categories) {
  for (const f of c.families) {
    if (!famIds.has(f)) err(`category "${c.id}" lists unknown family "${f}"`);
    used.add(f);
  }
}
for (const f of famIds) if (!used.has(f)) warnings.push(`family "${f}" is not listed in any category`);

const variantIds = [];
for (const f of m.families) {
  for (const v of f.variants) {
    variantIds.push(`${f.id}/${v.id}`);
    if (!m.images[v.image]) err(`variant "${f.id}/${v.id}" points to unknown image "${v.image}"`);
    if (!m.installers[v.install]) err(`variant "${f.id}/${v.id}" uses undeclared installer "${v.install}"`);
    if (v.storage && !['emmc', 'nand'].includes(v.storage)) err(`variant "${f.id}/${v.id}" has unknown storage "${v.storage}"`);
  }
  for (const d of dup(f.variants.map((v) => v.id))) err(`family "${f.id}" has duplicate variant id "${d}"`);
}

// Every installer needs a guide in English; Portuguese is optional (falls back to English).
for (const key of [...Object.keys(m.installers), 'first-access']) {
  if (!existsSync(join(root, 'src/guides', key, 'en.md'))) err(`missing guide src/guides/${key}/en.md`);
  for (const l of LANGS.filter((x) => x !== 'en')) {
    if (!existsSync(join(root, 'src/guides', key, `${l}.md`))) warnings.push(`no ${l} guide for "${key}" (English will be shown)`);
  }
}

for (const [key, img] of Object.entries(m.images)) {
  if (!img.file?.endsWith('.img.xz')) err(`image "${key}": file should end in .img.xz`);
  if (img.md5 && !/^[0-9a-f]{32}$/.test(img.md5)) err(`image "${key}": md5 is not 32 hex chars`);
  if (img.sha256 && !/^[0-9a-f]{64}$/.test(img.sha256)) err(`image "${key}": sha256 is not 64 hex chars`);
  if (!img.sha256) (strict ? err : (s) => warnings.push(s))(`image "${key}": sha256 is empty`);
  if (!img.size_bytes) (strict ? err : (s) => warnings.push(s))(`image "${key}": size_bytes is empty`);
}

// Photo credits must refer to real variants. CC photos carry a licence; product photos only need a source.
const allVariantNames = new Set(m.families.flatMap((f) => f.variants.map((v) => v.id)));
for (const [id, c] of Object.entries(credits)) {
  if (!allVariantNames.has(id)) err(`credits.json: "${id}" is not a variant id`);
  const fields = c.kind === 'product' ? ['source', 'sourceName'] : ['author', 'license', 'licenseUrl', 'source', 'sourceName'];
  for (const k of fields) if (!c[k]) err(`credits.json: "${id}" has no ${k}`);
}
// Photos without an entry fall back to a generic "product photo" note.
const noCredit = [...allVariantNames].filter((id) => existsSync(join(root, 'public/devices', `${id}.webp`)) && !credits[id]);
if (noCredit.length) warnings.push(`${noCredit.length} photo(s) without a credits.json entry (shown as "product photo"): ${noCredit.join(', ')}`);

for (const w of warnings) console.warn('warn ', w);
for (const e of errors) console.error('error', e);
console.log(`manifest: ${variantIds.length} variants, ${Object.keys(m.images).length} images, ${errors.length} error(s), ${warnings.length} warning(s)`);
process.exit(errors.length ? 1 : 0);
