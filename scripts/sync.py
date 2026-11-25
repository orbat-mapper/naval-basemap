"""Copy the Naval basemap out of a TacTrace checkout into this repo.

    python3 scripts/sync.py path/to/tactrace

The style lives inline in TacTrace's public/config/mapConfig.json (entry
"tactrace-naval"), with its sprite and fonts next to it. Here it becomes a
standalone style/naval.json. Its sprite and font URLs are absolute Pages URLs,
since MapLibre doesn't resolve relative ones; the TacTrace configuration's
styleUrl is absolute too, so a downloaded copy of the configuration still works.
"""

import json
import shutil
import sys
from pathlib import Path

BASE = "https://orbat-mapper.github.io/naval-basemap/"

src = Path(sys.argv[1]).expanduser() / "public" / "config"
here = Path(__file__).resolve().parent.parent

config = json.loads((src / "mapConfig.json").read_text())
entry = next(e for e in config["basemaps"] if e["name"] == "tactrace-naval")
style = json.loads(json.dumps(entry["style"]))

style["name"] = "Naval"
style["metadata"] = {
    "description": entry["description"],
    "attribution": entry.get("attribution", ""),
}
style["sprite"] = BASE + "style/sprite/naval"
for name, faces in style.get("font-faces", {}).items():
    style["font-faces"][name] = [
        {**face, "url": BASE + face["url"]} for face in faces
    ]
# A standalone style opens somewhere sensible: the GIUK gap.
style = {"version": style.pop("version"), "name": style.pop("name"),
         "metadata": style.pop("metadata"), "center": [-10.5, 64.0], "zoom": 3.5,
         **style}

(here / "style" / "sprite").mkdir(parents=True, exist_ok=True)
(here / "style" / "naval.json").write_text(json.dumps(style, indent=2, ensure_ascii=False) + "\n")
for f in ["naval.json", "naval.png", "naval@2x.json", "naval@2x.png"]:
    shutil.copy(src / "sprites" / f, here / "style" / "sprite" / f)
shutil.copytree(src / "fonts" / "vt323", here / "fonts" / "vt323", dirs_exist_ok=True)

# The TacTrace configuration for the hosted style: Naval plus the stock
# OpenFreeMap basemaps, so loading it doesn't leave only one choice.
keep = {"openfreemap-positron", "openfreemap-liberty", "openfreemap-dark"}
hosted = {k: v for k, v in entry.items() if k != "style"}
hosted["name"] = "tactrace-naval"  # the id Page Basemaps and the picker preview know
hosted["sourceType"] = "style"
hosted["styleUrl"] = BASE + "style/naval.json"
tactrace = {
    "basemaps": [hosted] + [e for e in config["basemaps"] if e["name"] in keep],
    **({"providers": config["providers"]} if "providers" in config else {}),
    **({"terrain": config["terrain"]} if "terrain" in config else {}),
}
(here / "tactrace-config.json").write_text(json.dumps(tactrace, indent=2, ensure_ascii=False) + "\n")
print("synced style/naval.json, sprite, fonts and tactrace-config.json")
