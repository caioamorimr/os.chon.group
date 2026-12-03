import type { Lang } from '../i18n';

// Shape of a compiled Markdown module (frontmatter fields are optional).
type GuideModule = { frontmatter?: { title?: string; pending?: boolean; requirements?: string[] }; Content: any };

const mods = import.meta.glob('../guides/*/*.md', { eager: true }) as Record<string, GuideModule>;

// Returns the guide in the requested language, or the English one with fallback=true.
export function getGuide(id: string, lang: Lang) {
  const own = mods[`../guides/${id}/${lang}.md`];
  if (own) return { mod: own, fallback: false };
  return { mod: mods[`../guides/${id}/en.md`], fallback: lang !== 'en' };
}
