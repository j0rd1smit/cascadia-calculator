from __future__ import annotations

from functools import lru_cache

from cascadia_score_calculator.score_calculation.data_models.animal_group import AnimalGroup
from cascadia_score_calculator.score_calculation.data_models.board import Board
from cascadia_score_calculator.score_calculation.data_models.neighbor_direction import NeighborDirection
from cascadia_score_calculator.score_calculation.data_models.tile import Tile
from cascadia_score_calculator.score_calculation.data_models.token_type import TokenType


def wapiti_score_calculator_a(board: Board) -> int:
    groups = AnimalGroup.find_all_groups_for(board, TokenType.wapiti)
    score = 0

    for group in groups:
        line_groups = tuple(_LineWapitiGroup(tile) for tile in group.tiles)
        score += lru_cache(maxsize=2 ** 14)(_calc_max_score_for_wapiti_group_a)(line_groups, board)

    return score


def _calc_max_score_for_wapiti_group_a(groups: tuple[_LineWapitiGroup, ...], board: Board) -> int:
    merge_options: list[tuple[_LineWapitiGroup, ...]] = []
    _groups = list(groups)

    for i in range(len(groups)):
        for j in range(i + 1, len(groups)):
            group_i = groups[i]
            group_j = groups[j]

            for merge_option in group_i.get_merge_options(group_j, board):
                remaining_groups = groups[:i] + groups[i + 1:j] + groups[j + 1:] + (merge_option,)
                merge_options.append(remaining_groups)

    if len(merge_options) == 0:
        return sum(group.get_score() for group in groups)

    max_score = 0

    for option in merge_options:
        score = _calc_max_score_for_wapiti_group_a(option, board)
        max_score = max(max_score, score)

    return max_score


class _LineWapitiGroup:
    def __init__(self, tiles: tuple[Tile, ...] | Tile, direction: NeighborDirection | None = None) -> None:
        if isinstance(tiles, Tile):
            tiles = (tiles,)
        assert isinstance(tiles, tuple), f"Expected tuple, got {type(tiles)}"
        if direction is None:
            assert len(tiles) == 1, "Expected direction to be None only for single tile groups"
        else:
            assert len(tiles) > 1, "Expected direction to be set for groups with more than one tile"

        # Tiles in order tile_i -> tile_i+1 is connected in a direction
        # and tile_i+1 -> tile_i is connected in the opposite direction
        self.tiles = tiles
        self.direction = direction

    @property
    def size(self) -> int:
        return len(self.tiles)

    @property
    def head(self) -> Tile:
        return self.tiles[-1]

    @property
    def tail(self) -> Tile:
        return self.tiles[0]

    def get_merge_options(self, other: _LineWapitiGroup, board: Board) -> list[_LineWapitiGroup]:
        options = []

        if len(set(self.tiles).intersection(other.tiles)) > 0:
            return options

        if len(self.tiles) + len(other.tiles) > 4:
            return options

        if self.size == 1 and other.size == 1:
            assert self.head == self.tail
            assert other.head == other.tail
            tile = self.head
            other_tile = other.head

            # The problem is symmetrical, so avoid duplicate computation,
            # we only add self -> other, and not other -> self
            for direction in NeighborDirection:

                neighbor_in_direction = board.get_neighbors(tile).get(direction)
                if neighbor_in_direction == other_tile:
                    options.append(_LineWapitiGroup(self.tiles + other.tiles, direction))

            return options

        # We extend the largest group with the smallest group
        # This simplifies the logic, since the other case is symmetric
        largest_group = self if self.size > other.size else other
        smallest_group = self if self.size < other.size else other

        if board.get_neighbors(largest_group.head).get(largest_group.direction) == smallest_group.tail:
            options.append(_LineWapitiGroup(largest_group.tiles + smallest_group.tiles, largest_group.direction))

        if board.get_neighbors(largest_group.tail).get(largest_group.direction.opposite()) == smallest_group.head:
            options.append(_LineWapitiGroup(smallest_group.tiles + largest_group.tiles, largest_group.direction))

        return options

    def get_score(self) -> int:
        group_size = len(self.tiles)

        if group_size == 1:
            return 2
        if group_size == 2:
            return 5
        if group_size == 3:
            return 9
        if group_size == 4:
            return 13

        return 0

    def __repr__(self):
        return f"LineWapitiGroup({self.tiles}, {self.direction})"


def _is_line_in_direction(tiles: tuple[Tile, ...], direction: NeighborDirection, board: Board) -> bool:
    is_line = True

    for i in range(len(tiles) - 1):
        tile = tiles[i]
        next_tile = tiles[i + 1]
        neighbor = board.get_neighbors(tile).get(direction)

        if neighbor != next_tile:
            is_line = False
            break

    return is_line


def wapiti_score_calculator_b(board: Board, cache_size: int = 2 ** 14) -> int:
    groups = AnimalGroup.find_all_groups_for(board, TokenType.wapiti)
    score = 0

    for group in groups:
        line_groups = tuple(_DiamondWapitiGroup(tile) for tile in group.tiles)
        score += lru_cache(maxsize=cache_size)(_calc_max_score_for_wapiti_group_b)(line_groups, board)

    return score


def _calc_max_score_for_wapiti_group_b(
        groups: tuple[_DiamondWapitiGroup, ...],
        board: Board,
) -> int:
    merge_options: list[tuple[_DiamondWapitiGroup, ...]] = []
    _groups = list(groups)

    for i in range(len(groups)):
        for j in range(i + 1, len(groups)):
            group_i = groups[i]
            group_j = groups[j]

            for merge_option in group_i.get_merge_options(group_j, board):
                remaining_groups = groups[:i] + groups[i + 1:j] + groups[j + 1:] + (merge_option,)
                merge_options.append(remaining_groups)

    if len(merge_options) == 0:
        return sum(group.get_score(board) for group in groups)

    max_score = 0

    for option in merge_options:
        score = _calc_max_score_for_wapiti_group_b(option, board)
        max_score = max(max_score, score)

    return max_score


class _DiamondWapitiGroup:
    def __init__(
            self,
            tiles: tuple[Tile, ...] | Tile,
    ) -> None:
        if isinstance(tiles, Tile):
            tiles = (tiles,)
        assert isinstance(tiles, tuple), f"Expected tuple, got {type(tiles)}"

        self.tiles = tiles

    @property
    def size(self) -> int:
        return len(self.tiles)

    def get_merge_options(
            self,
            other: _DiamondWapitiGroup,
            board: Board,
    ) -> list[_DiamondWapitiGroup]:
        options = []

        if len(set(self.tiles).intersection(other.tiles)) > 0:
            return options

        if len(self.tiles) + len(other.tiles) > 4:
            return options

        if self.size == 1 and other.size == 1:
            if _are_neighbors(self.tiles[0], other.tiles[0], board):
                options.append(_DiamondWapitiGroup(self.tiles + other.tiles))
            return options

        largest_group = self if self.size > other.size else other
        smallest_group = self if self.size < other.size else other

        if largest_group.size == 2 and smallest_group.size == 1:
            if _forms_partial_diamond(largest_group.tiles + smallest_group.tiles, board):
                options.append(_DiamondWapitiGroup(largest_group.tiles + smallest_group.tiles))

        elif largest_group.size == 2 and smallest_group.size == 2:
            if _forms_diamond(largest_group.tiles + smallest_group.tiles, board):
                options.append(_DiamondWapitiGroup(largest_group.tiles + smallest_group.tiles))

        if largest_group.size == 3 and smallest_group.size == 1:
            if _forms_diamond(largest_group.tiles + smallest_group.tiles, board):
                options.append(_DiamondWapitiGroup(largest_group.tiles + smallest_group.tiles))

        return options

    def get_score(self, board: Board) -> int:
        group_size = len(self.tiles)

        if group_size == 1:
            return 2

        if group_size == 2:
            return 5

        if _forms_partial_diamond(self.tiles, board):
            return 9

        if _forms_diamond(self.tiles, board):
            return 13

        return 0


@lru_cache(maxsize=2 ** 10)
def _forms_partial_diamond(tiles: tuple[Tile, ...], board: Board) -> bool:
    if len(tiles) != 3:
        return False

    neighbors_per_tile = {tile: 0 for tile in tiles}

    for tile in tiles:
        neighbors = board.get_neighbors(tile)
        for neighbor in neighbors.values():
            if neighbor in neighbors_per_tile:
                neighbors_per_tile[neighbor] += 1

    counts = sorted(neighbors_per_tile.values())
    return counts == [2, 2, 2]


@lru_cache(maxsize=2 ** 10)
def _forms_diamond(tiles: tuple[Tile, ...], board: Board) -> bool:
    if len(tiles) != 4:
        return False

    neighbors_per_tile = {tile: 0 for tile in tiles}

    for tile in tiles:
        neighbors = board.get_neighbors(tile)
        for neighbor in neighbors.values():
            if neighbor in neighbors_per_tile:
                neighbors_per_tile[neighbor] += 1

    counts = sorted(neighbors_per_tile.values())
    return counts == [2, 2, 3, 3]


@lru_cache(maxsize=2 ** 10)
def _are_neighbors(
        tile1: Tile,
        tile2: Tile,
        board: Board,
) -> bool:
    for direction in NeighborDirection:
        if board.get_neighbors(tile1).get(direction) == tile2:
            return True
    return False


def wapiti_score_calculator_c(board: Board) -> int:
    groups = AnimalGroup.find_all_groups_for(board, TokenType.wapiti)

    return sum(_get_score_for_group_c(group) for group in groups)


def _get_score_for_group_c(group: AnimalGroup) -> int:
    if group.size == 1:
        return 2

    if group.size == 2:
        return 4

    if group.size == 3:
        return 7

    if group.size == 4:
        return 10

    if group.size == 5:
        return 14

    if group.size == 6:
        return 18

    if group.size == 7:
        return 23

    if group.size >= 8:
        return 28

    return 0


def wapiti_score_calculator_d(board: Board) -> int:
    groups = AnimalGroup.find_all_groups_for(board, TokenType.wapiti)
    score = 0
    for group in groups:
        tile_groups = tuple(_CircleWapitiGroup(tile) for tile in group.tiles)
        score += _calc_max_score_for_wapiti_group_d(tile_groups, board)

    return score



def _calc_max_score_for_wapiti_group_d(
        groups: tuple[_CircleWapitiGroup, ...],
        board: Board,
) -> int:
    merge_options: list[tuple[_CircleWapitiGroup, ...]] = []

    for i in range(len(groups)):
        for j in range(i + 1, len(groups)):
            group_i = groups[i]
            group_j = groups[j]

            for merge_option in group_i.get_merge_options(group_j, board):
                remaining_groups = groups[:i] + groups[i + 1:j] + groups[j + 1:] + (merge_option,)
                merge_options.append(remaining_groups)

    if len(merge_options) == 0:
        return sum(group.get_score(board) for group in groups)

    max_score = 0
    for option in merge_options:
        score = _calc_max_score_for_wapiti_group_d(option, board)
        max_score = max(max_score, score)

    return max_score


class _CircleWapitiGroup:
    def __init__(
            self,
            tiles: tuple[Tile, ...] | Tile,
            directions: list[NeighborDirection] | None = None,
    ) -> None:
        if isinstance(tiles, Tile):
            tiles = (tiles,)
        assert isinstance(tiles, tuple), f"Expected tuple, got {type(tiles)}"

        self.tiles = tiles
        self.directions = [] if directions is None else directions
        assert len(self.tiles) - 1 == len(
            self.directions), f"Expected len(tiles) == len(directions) - 1, got {len(tiles)} != {len(self.directions) - 1}"

    @property
    def size(self) -> int:
        return len(self.tiles)

    @property
    def head(self) -> Tile:
        return self.tiles[-1]

    @property
    def tail(self) -> Tile:
        return self.tiles[0]

    def get_merge_options(self, other: _CircleWapitiGroup, board: Board) -> list[_CircleWapitiGroup]:
        if len(set(self.tiles).intersection(other.tiles)) > 0:
            return []

        if len(self.tiles) + len(other.tiles) > 6:
            return []

        if self.size == 1 and other.size == 1:
            assert self.head == self.tail
            assert other.head == other.tail
            tile = self.head
            other_tile = other.head
            options = []
            for direction in NeighborDirection.clockwise():
                neighbor_in_direction = board.get_neighbors(tile).get(direction)
                # Both orders: only one of them can grow clockwise into the rest of the ring.
                if neighbor_in_direction == other_tile:
                    options.append(_CircleWapitiGroup(self.tiles + other.tiles, [direction]))
                    options.append(_CircleWapitiGroup(other.tiles + self.tiles, [direction.opposite()]))

            return options

        options = []
        # self_head -> other_tail connection
        direction_between_groups = self._find_direction_between_head_and_other_tail(other, board)
        if direction_between_groups is not None:
            combined_directions = self.directions + [direction_between_groups] + other.directions

            if _is_clockwise_list_of_directions(combined_directions):
                options.append(_CircleWapitiGroup(self.tiles + other.tiles, combined_directions))

        # other_head -> self_tail connection
        direction_between_groups_reversed = other._find_direction_between_head_and_other_tail(self, board)
        if direction_between_groups_reversed is not None:
            combined_directions_reversed = other.directions + [direction_between_groups_reversed] + self.directions

            if _is_clockwise_list_of_directions(combined_directions_reversed):
                options.append(_CircleWapitiGroup(other.tiles + self.tiles, combined_directions_reversed))

        return options

    def _find_direction_between_head_and_other_tail(
            self: _CircleWapitiGroup,
            group2: _CircleWapitiGroup,
            board: Board
    ) -> NeighborDirection | None:
        direction_between_groups = None
        for direction in NeighborDirection.clockwise():
            if board.get_neighbors(self.head).get(direction) == group2.tail:
                direction_between_groups = direction
                break

        return direction_between_groups

    def get_score(self, board: Board):
        if self.size == 1:
            return 2

        if self.size == 2:
            return 5

        if self.size == 3:
            return 8

        if self.size == 4:
            return 12

        if self.size == 5:
            return 16

        if self.size == 6:
            return 21

        return 0


def _is_clockwise_list_of_directions(directions: list[NeighborDirection]) -> bool:
    if len(directions) < 2:
        return True

    for i in range(len(directions) - 1):
        direction_i = directions[i]
        direction_i_plus_1 = directions[i + 1]

        if _get_next_direction_in_clockwise_circle(direction_i) != direction_i_plus_1:
            return False

    return True



def _get_next_direction_in_clockwise_circle(direction: NeighborDirection) -> NeighborDirection:
    options = {
        NeighborDirection.NORTH_NORTH_EAST: NeighborDirection.EAST,
        NeighborDirection.EAST: NeighborDirection.SOUTH_SOUTH_EAST,
        NeighborDirection.SOUTH_SOUTH_EAST: NeighborDirection.SOUTH_SOUTH_WEST,
        NeighborDirection.SOUTH_SOUTH_WEST: NeighborDirection.WEST,
        NeighborDirection.WEST: NeighborDirection.NORTH_NORTH_WEST,
        NeighborDirection.NORTH_NORTH_WEST: NeighborDirection.NORTH_NORTH_EAST,
    }

    return options[direction]