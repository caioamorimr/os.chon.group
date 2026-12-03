# Licensing

This repository mixes material with different licences. [`LICENSE`](LICENSE) (CC BY 4.0) covers only the part listed first.

| What | Where | Licence |
| --- | --- | --- |
| Original work by CHON group: source code, install guides, interface strings, catalog data, scripts, documentation, logo, favicons and the social preview image | everything not listed below | [CC BY 4.0](LICENSE) |
| Raspberry Pi board photos (cropped, background removed, resized) | `public/devices/{1b,1b-plus,2b,3b,3b-plus,4,zero-w,zero-2w}.webp` | CC BY-SA 2.0 / 3.0 / 4.0, as recorded per photo in [`src/data/credits.json`](src/data/credits.json). The edited files stay under the **same** ShareAlike licence as the original. |
| Raspberry Pi 5 photo (cropped, background removed, resized) | `public/devices/5.webp` | CC BY 4.0, author in `credits.json` |
| TV box product photos | `public/devices/{mxq-4k,mxq-pro-4k,mxq-pro-4k-5g,tx2,tx8,h10}.webp` | **Not covered by this repository's licence.** Product pictures of third-party devices, kept to help people identify their model. Rights stay with their owners. |
| Inter and Space Grotesk fonts (installed from npm, served by the built site) | `node_modules/` at build time → `dist/_astro/` | SIL Open Font License 1.1, text in [`public/licenses/fonts-OFL.txt`](public/licenses/fonts-OFL.txt) |

The ShareAlike photos are separate works that the site displays next to the rest of the content. They do not change the licence of the code, guides or text, and the CC BY 4.0 grant above does not relicense them.

## Rules to keep it that way

- `public/og-image.png` must not contain third-party photos. `scripts/og-image.py` draws it from original artwork only.
- Adding or replacing a photo in `public/devices/` means updating `src/data/credits.json` in the same commit (author, licence, licence URL, source). `npm run validate` warns when an entry is missing.
- A photo that is not under a Creative Commons licence or in the public domain does not belong in `public/devices/` without the owner's permission. Record that permission here.
- The `foot.license` string in `src/i18n.ts` says "except photos" on purpose. Do not shorten it back to a blanket "CC BY 4.0".

_This file describes how the project is organised. It is not legal advice._
