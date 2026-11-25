# Naval basemap

A green phosphor vector display style for [MapLibre GL JS](https://maplibre.org/) 6.19 or later:
black land and sea, glowing green coastlines, dashed borders, letter-spaced labels in a terminal
font, a dotted sea and faint scanlines. Made for [TacTrace](https://tactrace.orbat-mapper.app/).

- Preview: https://orbat-mapper.github.io/naval-basemap/
- MapLibre style: https://orbat-mapper.github.io/naval-basemap/style/naval.json
- TacTrace configuration: https://orbat-mapper.github.io/naval-basemap/tactrace-config.json

## Use it

MapLibre GL JS:

```js
new maplibregl.Map({
  container: "map",
  style: "https://orbat-mapper.github.io/naval-basemap/style/naval.json",
});
```

TacTrace: **Load configuration…** with the configuration URL above. It offers Naval alongside
OpenFreeMap's Positron, Liberty and Dark. Pair it with a Lat/Long Grid in green for a graticule.

## Contents

```text
style/naval.json      MapLibre style
style/sprite/naval*   two patterns: naval-dots (sea), naval-scanlines (whole map)
fonts/vt323/          VT323 woff2, Latin and Latin Extended
tactrace-config.json  TacTrace map configuration
index.html            preview
scripts/sync.py       refreshes the files above from a TacTrace checkout
```

The style draws its labels with MapLibre's `font-faces`, from the VT323 files, declared under
the name **Noto Sans Bold** with Latin `unicode-range`s. Latin text comes from VT323; every other
script (Cyrillic, Greek, Arabic, Hebrew, CJK) falls through to OpenFreeMap's Noto Sans Bold glyphs.
Labels show the English name where there is one, otherwise the local name.

## Update

The style is maintained in TacTrace (`public/config/mapConfig.json`, entry `tactrace-naval`).
To publish a change:

```sh
python3 scripts/sync.py path/to/tactrace
git commit -am "Sync Naval from TacTrace" && git push
```

GitHub Pages serves `main` as is; there is no build step.

## Credits

- Tiles and glyphs: [OpenFreeMap](https://openfreemap.org/), OpenMapTiles schema,
  © [OpenStreetMap](https://www.openstreetmap.org/copyright) contributors.
- [VT323](https://fonts.google.com/specimen/VT323) by Peter Hull, SIL Open Font License 1.1
  (`fonts/vt323/OFL.txt`).
