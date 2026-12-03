import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readdirSync, readFileSync, statSync } from 'node:fs';
import { join } from 'node:path';
import { ui } from '../src/i18n.ts';

test('en and pt-br define exactly the same keys', () => {
  const en = Object.keys(ui.en).sort();
  const pt = Object.keys(ui['pt-br']).sort();
  assert.deepEqual(en.filter((k) => !pt.includes(k)), [], 'keys missing in pt-br');
  assert.deepEqual(pt.filter((k) => !en.includes(k)), [], 'keys missing in en');
});

test('no empty strings', () => {
  for (const lang of ['en', 'pt-br'] as const) {
    for (const [k, v] of Object.entries(ui[lang])) assert.ok(v.trim().length > 0, `${lang}: "${k}" is empty`);
  }
});

function walk(dir: string, out: string[] = []): string[] {
  for (const name of readdirSync(dir)) {
    const p = join(dir, name);
    if (statSync(p).isDirectory()) walk(p, out);
    else if (/\.(astro|ts)$/.test(name)) out.push(p);
  }
  return out;
}

test('every literal t(lang, "key") used in src/ exists', () => {
  const missing: string[] = [];
  for (const file of walk('src')) {
    const src = readFileSync(file, 'utf8');
    // t(lang, 'key')  /  t('en', 'key')   (template-literal keys are dynamic and skipped)
    for (const m of src.matchAll(/\bt\(\s*(?:lang|'en'|'pt-br'|"en"|"pt-br")\s*,\s*'([^']+)'\s*\)/g)) {
      if (!(m[1] in ui.en)) missing.push(`${file}: ${m[1]}`);
    }
  }
  assert.deepEqual(missing, []);
});
