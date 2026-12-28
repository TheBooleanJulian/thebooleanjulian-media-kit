# TheBooleanJulian media kit

The page to send when someone asks for the TheBooleanJulian logo: https://media-kit.thebooleanjulian.dev.

<!-- tbj:badges:start · managed by thebooleanjulian-brand — edits inside are overwritten -->
[![License](https://img.shields.io/badge/license-AGPLv3%20%2F%20Commercial-00E5FF)](LICENSE)
[![thebooleanjulian.dev](https://img.shields.io/badge/by-thebooleanjulian.dev-05060D)](https://thebooleanjulian.dev)
<!-- tbj:badges:end -->

A static site on Cloudflare Workers. Everything served is in `public/`, committed, with no build on deploy.
Cloudflare Workers Builds deploys every push to `main`. Work on `feature/*`, PR into `dev`, then PR `dev` into `main`.
Sister site: [accurova-media-kit](https://github.com/TheBooleanJulian/accurova-media-kit), same layout and build script.

## What is in it

Full logo, frameless, monogram, square, name and a 16:9 screen version, in full colour, black and white.
PNG, SVG and PDF for all of them, JPG for the solid ones, one ZIP of everything, usage notes and text.

Link straight to a section with `#full`, `#frameless`, `#monogram`, `#square`, `#name`, `#screen`, `#using` or `#text`.

There is no full colour version on white: cyan on white is too faint to read.

## Changing it

| To change | Edit |
|---|---|
| Page wording, styling | `tools/page.html` |
| Sizes, margins, descriptions, a new version | `LOCKUPS` in `tools/build.py` |
| The logo artwork or its colours | `source/*.svg` (one path per colour) |

Then rebuild and commit `public/` too:

```
python -m pip install -r tools/requirements.txt
python tools/build.py
```

`public/index.html`, `public/logos/`, the ZIP, `og.png` and `favicon.svg` are generated. Don't edit them by hand.

## Where the artwork comes from

`logos/tbj-v2.png` is the original. `source/` holds vectors redrawn from it as exact lines and arcs in December 2026.
Colours are sampled from it: cyan `#00f5fd`, magenta `#fb05bb`, red `#fa3039`.
These are the logo's own colours, slightly different from the interface colours in thebooleanjulian-brand.

The TheBooleanJulian name and logos belong to Julian Cheung. They are here so that others can refer to TheBooleanJulian,
not for reuse. Site fonts (Chakra Petch, IBM Plex Sans, JetBrains Mono) are under the SIL Open Font License.

<!-- tbj:license:start · managed by thebooleanjulian-brand — edits inside are overwritten -->
## License

This project is dual licensed.

- **Community Edition** — [GNU Affero General Public License v3 (AGPLv3)](LICENSE). Free to use, modify, and self-host. If you distribute a modified version or run it as a network service, you must make the corresponding source available.
- **Commercial License** — for organisations that want to embed, modify, or distribute this software without AGPLv3's obligations. See [COMMERCIAL-LICENSE.md](COMMERCIAL-LICENSE.md).
<!-- tbj:license:end -->

<!-- tbj:footer:start · managed by thebooleanjulian-brand — edits inside are overwritten -->
---

<div align="center">
<sub>Built by <a href="https://github.com/TheBooleanJulian">@TheBooleanJulian</a> · <a href="https://thebooleanjulian.dev">thebooleanjulian.dev</a></sub>
</div>
<!-- tbj:footer:end -->
