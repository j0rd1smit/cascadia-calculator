# Scoring pipeline

`scoreDetections` (`frontend/src/services/scoring/scoreBoard.ts`) and `score_board` (`training/cascadia_score_calculator/score_calculation/score_board.py`) go from masks to the 25 scores. The numbers behind the choices: [[python-scorer-audit]].

1. Drop masks with a score below 0.5. Drop predictions without a tile mask.
2. Per tile: polygon is the convex hull of the tile mask whose hull lies closest to the centre of the crop, token is the highest-scoring mask, habitats are all habitat masks. Arrows are ignored.
3. Flatten: the median second moment of the tiles gives the matrix that turns them into regular hexagons of width 1. All distances after this are in tile widths.
4. Place: start at the tile nearest the middle, add touching tiles (gap at most 0.1), best fit first, error at most 0.45 of the average step or of the link itself, whichever is longer. The step between hexes is refitted from tiles within 2 hexes, which handles perspective.
   Tiles that touch nothing placed start a new island.
5. Neighbours and hawk lines come from grid positions only. Which side is called east is arbitrary, scores do not depend on it.
6. Habitat on a side: the nearest habitat within 0.15 of a point at 80% from the tile centre to the middle of the side. Only sides with a neighbour get one.
7. A corridor link needs the same habitat on both sides of the shared edge.

Steps 3 and 4 are in `training/cascadia_score_calculator/score_calculation/data_models/tile_grid.py`, 5 and 6 in `training/cascadia_score_calculator/score_calculation/data_models/board.py`.

## Two implementations
- Which tile an island starts at can differ on a tie, so parity compares neighbours, not grid positions.
- Python tries every merge order for elk, TypeScript solves herds exactly. That makes them independent checks of each other, up to 7 or 8 elk.
