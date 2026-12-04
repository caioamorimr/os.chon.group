// Shapes of src/data/manifest.json and src/data/credits.json.
// scripts/validate-manifest.mjs checks the same rules at CI time.

export type Image = {
  file: string;
  arch: string;
  size_gb: number;
  unpacked_gb?: number | string;
  date: string;
  size_bytes: number | null;
  md5: string | null;
  sha256: string | null;
};

export type Variant = {
  id: string;
  name: string;
  image: string; // key of Manifest.images
  install: string; // folder name under src/guides/
  storage?: 'emmc' | 'nand';
};

export type Family = {
  id: string;
  name: string;
  status: string;
  variants: Variant[];
};

export type Category = {
  id: string;
  name: string;
  families: string[]; // ids of Manifest.families
};

export type Manifest = {
  schema: number;
  release: string;
  base_url: string;
  installers: Record<string, { name: string; official?: boolean }>;
  images: Record<string, Image>;
  categories: Category[];
  families: Family[];
};

export type PhotoCredit =
  | {
      name: string;
      kind?: 'cc';
      author: string;
      license: string;
      licenseUrl: string;
      source: string;
      sourceName: string;
    }
  | {
      name: string;
      kind: 'product';
      source: string;
      sourceName: string;
    };
