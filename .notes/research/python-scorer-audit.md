# Python scorer measured

Measured on 111 saved browser detections, 94 of them with 8 or more annotated tiles. Rules: [[cascadia-scoring-rules]]. How it works: [[scoring-pipeline]].

## Accuracy
- All 125 labels of the 5 labelled boards match, on the Python pipeline's detections and on the site's: [[perception-pipeline]].
- Three original fox A labels did not count adjacent foxes. The labels in `fixtures/boards/` are corrected.
- Against scores from the hand-drawn annotations: 2095 of 2350 scores right, 34 of 94 boards fully right. The scorer before the hex grid and rule fixes: 1867 and 7.
  The annotation scores come from the current rules, so part of the fox and hawk gain is by definition. On the labelled boards the annotations give all 25 habitat labels.

## Why a hex grid
Neighbour angles fit a 60 degree grid badly on a stretched or tilted photo (1 is perfect):

| Photo | no correction | flattened |
|---|---|---|
| steep camera | 0.13 | 0.94 |
| slightly tilted camera | 0.42 | 0.95 |

- Stretching a photo gives the same neighbours on all 111 boards, so the photo's size is not needed.
- A fixed step instead of a refitted one loses 4 links on a labelled board (`cascadia_components_4`).
- What it still loses are tile fragments at the photo's edge, and photos of loose tiles that are not a board.
- Placement errors are relative to the link when that is longer than average. Relative to the average step alone, a board seen 50 degrees from straight down with a 69 degree lens falls apart: 17 of 30 random boards, now 1 of 30.
- Gaps between touching tiles are under 0.05 tile widths, loose tiles start at 0.14.
- A loose tile or a second board within 0.1 tile width of the board can be linked to it. Not seen in the annotated photos. The error scale that keeps steep photos together makes this slightly more likely on flat ones.

## Habitat on a side
| Method | corridors right, of 490 |
|---|---|
| tile corner nearest the shared side | 402 |
| 80% towards the middle of the side | 418 |
| forcing one habitat or two halves of three sides | 366, many tiles have three habitats |

The search distance around that point barely matters above 0.15 tile widths (402 of 470 corridors), at 0.1 it is 397. From 0.2 on, the other half of a split tile is in reach.

## Cost
Elk A, B and D try every merge order. Card D is the slowest: a compact herd of 7 takes 2 s, of 8 takes 10 s, two rows of 9 over 25 s. The saved boards take up to 6 s.
