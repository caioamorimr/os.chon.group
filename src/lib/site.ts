import { existsSync } from 'node:fs';
import { join } from 'node:path';
import manifest from '../data/manifest.json';
import credits from '../data/credits.json';
import type { Lang } from '../i18n';
import type { Category, Family, Image, Manifest, PhotoCredit, Variant } from './types';

export const catalog = manifest as Manifest;
export const photoCredits = credits as Record<string, PhotoCredit>;

export const prefix = (lang: Lang) => (lang === 'en' ? '' : '/pt-br');

export function getCategory(id: string): Category {
  const c = catalog.categories.find((x) => x.id === id);
  if (!c) throw new Error(`manifest.json: unknown category "${id}"`);
  return c;
}
export function getFamily(id: string): Family {
  const f = catalog.families.find((x) => x.id === id);
  if (!f) throw new Error(`manifest.json: unknown family "${id}"`);
  return f;
}
export const familiesOf = (cat: Category): Family[] => cat.families.map(getFamily);
export const isSingleFamily = (cat: Category) => cat.families.length === 1;
export function imageOf(v: Variant): Image {
  const img = catalog.images[v.image];
  if (!img) throw new Error(`manifest.json: variant "${v.id}" points to unknown image "${v.image}"`);
  return img;
}
export const downloadUrl = (img: Image) => `${catalog.base_url}/${img.file}/download`;

export const categoryPath = (lang: Lang, cat: Category) => `${prefix(lang)}/${cat.id}/`;
export const variantPath = (lang: Lang, cat: Category, fam: Family, v: Variant) =>
  `${prefix(lang)}/${cat.id}/${isSingleFamily(cat) ? '' : fam.id + '/'}${v.id}/`;

export const displayName = (cat: Category, v: Variant) => (isSingleFamily(cat) ? `${cat.name} ${v.name}` : v.name);
const STORAGE: Record<string, string> = { emmc: 'eMMC', nand: 'NAND' };
export const storageLabel = (s: string) => STORAGE[s] ?? s.toUpperCase();

export const countImages = (cat: Category) =>
  new Set(familiesOf(cat).flatMap((f) => f.variants.map((v) => v.image))).size;

// Builds and `astro dev` run with the project root as the working directory (npm scripts guarantee it).
// Fail loudly instead of silently falling back to the icon for every device.
const DEVICES_DIR = join(process.cwd(), 'public', 'devices');
if (!existsSync(DEVICES_DIR)) {
  throw new Error(`Device photos not found at ${DEVICES_DIR}. Run astro from the project root (use "npm run dev" / "npm run build").`);
}
export const devicePhoto = (id: string): string | null => (existsSync(join(DEVICES_DIR, `${id}.webp`)) ? `/devices/${id}.webp` : null);
export const deviceCredit = (id: string): PhotoCredit | null => photoCredits[id] ?? null;
