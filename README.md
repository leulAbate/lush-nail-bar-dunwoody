# Lush Nail Bar Dunwoody

A one-page website concept. Live at https://leulabate.github.io/lush-nail-bar-dunwoody/

## Where to change things

| To change | Edit |
|---|---|
| Phone, links, hours, holidays, pedicures, services, reviews | `source/content.json` |
| Headlines, paragraphs, address, order of sections | `source/page.html` |
| Colors, fonts, spacing, layout | `source/style.css` |
| Video, scrolling effects, "open now" | `source/app.js` |
| Browser title, search description, logo | `source/build.py` |
| Pictures and video | `assets/` |

`index.html`, `favicon.svg`, `robots.txt` and `sitemap.xml` are made by the build. Don't edit them by hand.

## Making a change

1. Edit the file from the table.
2. Rebuild: `python3 source/build.py`
3. Preview: `python3 -m http.server 8765 --bind 127.0.0.1`, then open http://localhost:8765
4. Publish: commit and push to `main`. The live site updates in a minute or two.

Hours use 24-hour time, such as `"19:45"`. Use `null` in place of a weekday's hours if the salon is closed that day.
The words "nine" pedicures in `page.html` and `build.py` need changing if the number changes.
The address also appears in `build.py`, for Google.

## Before this becomes the salon's real website

In `source/content.json`, under `launch`, set both to `false`, then rebuild and publish:

- `hidden_from_search` keeps the page out of Google.
- `show_concept_note` shows the "Independent redesign concept" line in the footer.

Also update `site_url` if the web address changes, and have the salon confirm hours and services.

## Undoing a change

Every published version is kept in this repository's history, so any earlier one can be restored.

## Remaking the 3D images (rarely needed)

`source/3d/` holds the scenes and full-quality originals. Needs Python 3.11 and a Mac with Apple graphics:
`pip install -r source/3d/requirements.txt`

- Hero film: `python source/3d/film.py --shot hero --frames 0:144 --n 144 --spp 36 --out frames-wide`,
  then `python source/3d/encode_film.py wide frames-wide`
- Phone film: the same with `--shot tall --w 1080 --h 1920 --spp 24 --out frames-tall`, then `encode_film.py tall frames-tall`
- Nails: `python source/3d/nails.py --out source/3d/originals`
- Close-up: `python source/3d/film.py --shot macro --w 1500 --h 1700 --spp 64 --frames 20 --out frames-closeup`,
  saved as `originals/closeup.png`
- Web versions of the images: `python source/3d/prepare_images.py`

The film renders take a long time.

## Automatic check

With Google Chrome and Node installed: `cd source/checks && npm install && node check.js <address>`.
It reports on the video, scrolling, links, errors and overlapping text.
