# Naval basemap

A green phosphor vector display style for [MapLibre GL JS](https://maplibre.org/) 6.19 or later:
black land and sea, glowing green coastlines, dashed borders, letter-spaced labels in a terminal
font, a dotted sea and faint scanlines. Made for [TacTrace](https://tactrace.orbat-mapper.app/).

An amber phosphor variant, **Naval Amber**, is identical apart from its colours.

- Preview: https://orbat-mapper.github.io/naval-basemap/ (amber: `?variant=amber`)
- MapLibre style: https://orbat-mapper.github.io/naval-basemap/style/naval.json
- Amber style: https://orbat-mapper.github.io/naval-basemap/style/naval-amber.json
- TacTrace configuration: https://orbat-mapper.github.io/naval-basemap/tactrace-config.json

## Use it

MapLibre GL JS:

```js
new maplibregl.Map({
  container: "map",
  style: "https://orbat-mapper.github.io/naval-basemap/style/naval.json",
});
```

TacTrace offers Naval in its basemap picker, loaded from this site. The configuration URL above
is for other TacTrace deployments: **Load configuration…** offers Naval and Naval Amber alongside OpenFreeMap's
Positron, Liberty and Dark. Pair it with a Lat/Long Grid in green (or amber) for a graticule.

## Contents

```text
style/naval.json          MapLibre style, green (#3dff5a bright, #22b83c dim)
style/naval-amber.json    MapLibre style, amber (#ffb000 bright, #b87e00 dim)
style/sprite/naval*       two patterns: naval-dots (sea), naval-scanlines (whole map);
                          naval-amber* holds the same patterns in amber
fonts/vt323/              VT323 woff2, Latin and Latin Extended
tactrace-config.json      TacTrace map configuration
index.html                preview
scripts/make-variants.py  generates the amber style and sprite from the green ones
```

The style draws its labels with MapLibre's `font-faces`, from the VT323 files, declared under
the name **Noto Sans Bold** with Latin `unicode-range`s. Latin text comes from VT323; every other
script (Cyrillic, Greek, Arabic, Hebrew, CJK) falls through to OpenFreeMap's Noto Sans Bold glyphs.
Labels show the English name where there is one, otherwise the local name.

## Update

This repo is the style's home: edit `style/naval.json` here, then regenerate the amber variant and
commit and push:

```sh
python3 scripts/make-variants.py
```

The script (standard library only) writes `style/naval-amber.json` and the amber sprite from the
green originals, swapping the two phosphor colours, name, description and sprite URL. Don't edit
the generated files by hand. The black `naval-water` fill looks like nothing, but TacTrace draws
layers clipped to the land beneath it. To add another colour, add an entry to `VARIANTS` in the
script. GitHub Pages serves `main` as is, with no build step, so a push is live in TacTrace within a
few minutes. Sprite and font URLs in the style are absolute, since MapLibre doesn't resolve relative
ones.

## Credits

- Tiles and glyphs: [OpenFreeMap](https://openfreemap.org/), OpenMapTiles schema,
  © [OpenStreetMap](https://www.openstreetmap.org/copyright) contributors.
- [VT323](https://fonts.google.com/specimen/VT323) by Peter Hull, SIL Open Font License 1.1
  (`fonts/vt323/OFL.txt`).
