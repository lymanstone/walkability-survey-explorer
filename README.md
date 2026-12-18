# Walkability survey explorer

An interactive page for exploring how survey respondents define "walkability," from the Institute for Family Studies.

Open `index.html` through any web server (it loads `data.json`), or visit the GitHub Pages site for this repository.

## What it shows

- How written definitions split between *destinations* (places within reach, daily needs, not needing a car) and *the walk itself* (sidewalks, traffic, safety, comfort)
- Word clouds split by location type, family size, ideal family size, age, marital status, and walkability history
- Which checklist features respondents count as walkable, by group
- How written themes relate to checked features
- Stated walking-distance limits and destinations named
- Short computed findings

## Data

`data.json` holds one record per respondent: demographic answers, which randomized feature list they saw and what they checked, theme and destination tags coded from their written answer, stated distance limits, and the answer's word list after stop-word removal. It does not contain the full written answers, IP addresses, or locations.

The sample is opt-in, mostly arriving via X/Twitter links, and skews married and pronatalist. It describes what walkability means to this audience, not to Americans at large.

## Rebuilding the data

`build/` holds the Python scripts that produce `data.json` from the raw survey exports (Alchemer CSV and SPSS zip). The raw exports are not in this repository. Place them two folders above `build/` and run:

```
python build/build.py
```

Theme coding rules are in `build/themes.py`.
