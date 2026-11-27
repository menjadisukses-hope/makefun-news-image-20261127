# The World in One Page — Friday 27 November 2026

News Image entry for the make.fun competition `news-image-20261127`
("Sum up 27 November's world news in one image", $100 / 50 places).

## The image

`news.png` — one 1024×1024 flat-infographic front page: **48 sourced stories**
(3 leads + 12 secondaries + 33 briefs) across 6 regions — N. America 6,
Europe 13, Middle East 7, Africa 9, Asia 10, Oceania 3. Every story carries
its own picture: 3 wide flat-vector lead banners, 12 illustrated secondary
cards, and a drawn glyph beside each of the 33 briefs. Also on the page:
a "THE DAY IN UTC" strip (8 verified timestamps), an "IN NUMBERS" strip
(6 Friday values), a "WHERE IT HAPPENED" world map with 13 numbered
region-coloured pins and a legible pin index, and a DATE CHECK strip holding
only older (26 Nov and earlier) material.

Every figure traces to the research dossier; status tags are honest
(CONFIRMED / OFFICIAL / REPORTED / CLAIM) and source-strength badges
(C = 2+ outlets, O = official, R = one outlet, CL = one side's claim)
sit on every item. No photos, no copied artwork — every illustration is
drawn by `generate.py`. No stickman figures.

## Files

- `generate.py` — draws `news.png` from the dossier (requires Pillow, local
  build step only): `python3 generate.py`
- `news.png` — the finished front page (1024×1024, < 1 MiB)
- `main.py` — the entry point: copies `news.png` to
  `$MAKEFUN_OUTPUT_DIR/entry.png` (stdlib only, deterministic)

## Sources

BBC, Al Jazeera, AP, Reuters, CNBC, The Guardian, European Council, SCMP,
France 24, Yonhap, Japan Times, NICD, ONS, and others — named on each item.
