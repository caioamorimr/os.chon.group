# os.chon.group

Static site (Astro) that lists the chonOS images and shows an install guide per device.
Flow: device type → model → download and guide. English by default, Portuguese under `/pt-br/`.

The OS itself lives in [chon-group/dpkg-chonos](https://github.com/chon-group/dpkg-chonos). This repository is only the website.

## Run it

Requires **Node 22.23.4 or newer** (an Astro 7 requirement; `.nvmrc` pins it, `npm` refuses older versions).

```sh
git clone https://github.com/caioamorimr/os.chon.group.git
cd os.chon.group
npm ci              # installs exactly what package-lock.json says
npm run dev         # http://localhost:4321
```

Run every command from the project root: the build reads `public/devices/` relative to it and fails with a clear message otherwise.

| Command | What it does |
| --- | --- |
| `npm run dev` | dev server with hot reload |
| `npm run build` | writes the static site to `dist/` |
| `npm run preview` | serves `dist/` locally |
| `npm run validate` | checks `manifest.json` / `credits.json` (broken references, missing guides, bad checksums) |
| `npm run check` | type-checks `.astro` and `.ts` files |
| `npm test` | unit tests (`tests/`, Node's built-in runner, no extra packages) |
| `npm run ci` | validate + check + test + build, the same as the CI workflow |

Python 3 is only needed for the helper scripts. The ones that draw images need Pillow:
`python3 -m pip install -r scripts/requirements.txt`.

## Where things live

- `src/data/manifest.json`: single source of truth (categories, families, models, images, install method per model). Typed in `src/lib/types.ts`.
- `src/guides/<install-method>/<lang>.md`: the guides. The folder name must match the `install` field of a model. `first-access` is shown on every page. If a Portuguese file is missing, the English one is shown with a notice.
- `src/i18n.ts`: interface strings for both languages (a test keeps the two in sync).
- `src/data/credits.json`: photo credits, see *Licensing*.
- `scripts/`: `fill-manifest.py`, `fetch-stats.py`, `validate-manifest.mjs`, `og-image.py`, `cutout-device.py`.
- `deploy/`: `nginx.conf`, `deploy.sh`, `crontab.example`. `.github/workflows/`: CI and deploy.

## Look and feel

Graphite base with a cyan accent, product photos on dark stages. The palette lives in the `:root` variables at the top of `src/styles/global.css` (accents `--ac` / `--ac-2`, dark ink `--on` for text on cyan). Display text uses Space Grotesk and body text uses Inter, both self-hosted through `@fontsource-variable/*`, so the site makes no requests to Google Fonts.

Device photos are transparent WebP files in `public/devices/<variant-id>.webp`; `devicePhoto()` in `src/lib/site.ts` finds them by the variant `id`. A variant without a file falls back to the line icon, so a new model works before its photo exists.

- Raspberry Pi boards are top-down cut-outs with a transparent background, trimmed tight to the board and exported at max 800px.
- TV boxes are dark boxes on white product shots; the matte is rebuilt from luminance (threshold ~215), the interior is kept opaque and the edge band is filled with the nearest interior colour, which removes the white fringe you get from a plain alpha cut-out.
- `scripts/cutout-device.py` is the old helper for light backgrounds. It does not handle metal ports well; prefer a proper matting pass (`rembg` with `u2net` plus hole filling) and check the result on a dark stage.
- `scripts/og-image.py` re-renders `public/og-image.png` from original artwork (it draws the board and the box itself, so no third-party photo ends up in it). It needs `npm ci` first because it builds its font from `node_modules`.

## Licensing

Read [`NOTICE.md`](NOTICE.md) before adding or replacing a file.

- Original work by CHON group (code, guides, strings, data, scripts, logo) is [CC BY 4.0](LICENSE), like chonOS.
- Raspberry Pi photos come from Wikimedia Commons under CC BY-SA 2.0 / 3.0 / 4.0 (one is CC BY 4.0). The cut-outs are adaptations and **stay under the original licence**, so the site footer says "except photos". Attribution lives in `src/data/credits.json` (author, licence, licence URL, source) and is shown on every variant page and on `/credits/` and `/pt-br/credits/`.
- TV box photos are product pictures and are not covered by this repository's licence.
- Adding a photo means adding its `credits.json` entry in the same commit.

## Common changes

- **New model:** add an entry to the family's `variants`.
- **New chip:** add a family, a matching image, and list it in a category.
- **New install method:** add a folder under `src/guides/` with `en.md` (and `pt-br.md`), declare it under `installers`, and use its name in `install`.
- **Always:** `npm run validate` tells you what you forgot.

### New release

1. Change `release`, `base_url` and the `file` names in `manifest.json`.
2. Fill the checksums from the real images:
   ```sh
   python3 scripts/fill-manifest.py /path/to/images/        # hashes the files: size_bytes, md5, sha256
   # or, when the images are not on this machine:
   sha256sum *.img.xz > SHA256SUMS
   python3 scripts/fill-manifest.py --sums SHA256SUMS       # fills sha256 only
   ```
3. `npm run validate -- --strict-checksums` must pass before you publish. Without `--strict-checksums`, missing checksums are only warnings.

## Deploy

The output is plain static files, so the server needs no Node at runtime.

```sh
DEPLOY_TARGET=user@server:/var/www/os.chon.group/ ./deploy/deploy.sh
```

The script runs `npm ci` and `npm run ci`, then syncs `dist/` with rsync. It **never touches `stats.json`**: the file is rewritten on the server by cron, and a plain `rsync --delete` would replace it with the snapshot from the build. On a first deploy, when the server has no `stats.json`, the snapshot is copied once.

**Server setup**
1. Copy `deploy/nginx.conf` to `/etc/nginx/sites-available/os.chon.group`, enable it, get a certificate with certbot, `nginx -t && systemctl reload nginx`. The file sets TLS, gzip, long cache for `/_astro/`, and a strict CSP (the build contains no inline `<script>`; `vite.build.assetsInlineLimit: 0` in `astro.config.mjs` keeps it that way).
2. Install the cron line from `deploy/crontab.example`, and run `fetch-stats.py` once by hand.
3. Optional: turn on HSTS in `nginx.conf` after you have confirmed HTTPS works.

**GitHub Actions**
- `ci.yml` runs on every push and pull request.
- `deploy.yml` deploys on every push to `main` (and on demand, with an option to require checksums). It needs three secrets in an environment called `production`: `DEPLOY_TARGET`, `DEPLOY_SSH_KEY` (a key for a deploy-only user) and `DEPLOY_KNOWN_HOSTS` (`ssh-keyscan -H your-host`). Add required reviewers to that environment if you want manual approval.

Any static host (GitHub Pages, Cloudflare Pages, …) also works. In that case the daily statistics refresh becomes a scheduled workflow that runs `fetch-stats.py` and rebuilds.

The build also writes `sitemap-index.xml` (with pt-BR alternates), and `public/robots.txt` points to it.

## Statistics page

`/stats/` (and `/pt-br/stats/`) draws the charts in the browser from `/stats.json`. A snapshot is committed in `public/stats.json`, so the page works right after the first deploy. `scripts/fetch-stats.py` regenerates it from the SourceForge Download Stats API without rebuilding the site.

- If SourceForge does not answer, or the answer cannot be parsed, the old `stats.json` stays in place (`--allow-empty` overrides the second case).
- A `stats.json` with the wrong shape makes the page show the "no data" notice instead of a half-drawn chart.
- `--debug` also saves the first raw API response next to the output, useful if the format changes.
- To try the page with fake numbers: `cp scripts/sample-stats.json public/stats.json`. The page shows a notice saying the data is a sample.
- SourceForge counts every download of the files, including the ones that did not start on this site.

## Open items

- "How to identify your board" page (photos and chip markings per model).
- `sha256` for every image (run the release steps above once the images are final).
- Source and permission for the TV box product photos.
