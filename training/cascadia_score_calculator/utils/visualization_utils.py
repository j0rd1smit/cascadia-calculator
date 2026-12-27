from __future__ import annotations

import itertools
from typing import Iterator
from typing import Sequence

from sklearn.metrics import confusion_matrix
import seaborn as sns
import pandas as pd
import matplotlib.patches as patches
import matplotlib.pyplot as plt
from PIL import Image
from cycler import cycler

from cascadia_score_calculator.perception.bbox import BBox
from cascadia_score_calculator.score_calculation.data_models.board import Board
from cascadia_score_calculator.score_calculation.data_models.habitat_type import HabitatType
from cascadia_score_calculator.score_calculation.data_models.neighbor_direction import NeighborDirection
from cascadia_score_calculator.score_calculation.data_models.tile import Tile
from cascadia_score_calculator.utils.cartesian_utils import average_point

_DEFAULT_COLORS = [
    "tab:blue",
    "tab:orange",
    "tab:green",
    "tab:red",
    "tab:purple",
    "tab:brown",
    "tab:pink",
    "tab:gray",
    "tab:olive",
    "tab:cyan",
]


def draw_polygon(
        axis: plt.Axes,
        polygon: Sequence[tuple[float, float]],
        image_width: int,
        image_height: int,
        label: str | None = None,
        alpha: float = 0.5,
        linewidth: int = 3,
        color: str | None = None
) -> None:
    if color is None:
        color = next(_DEFAULT_COLORS_ITERATOR)

    _polygon: list[tuple[float, float]] = []
    for x, y in polygon:
        assert 0 <= x <= 1
        assert 0 <= y <= 1
        _polygon.append((x * image_width, y * image_height))

    patch_polygon = patches.Polygon(
        _polygon,
        closed=True,
        fill=True,
        facecolor=color,
        edgecolor=color,
        linewidth=linewidth,
        alpha=alpha,
        label=label,
    )
    axis.add_patch(patch_polygon)


def draw_bounding_box(
        axis: plt.Axes,
        xyxyn: tuple[float, float, float, float],
        image_width: int,
        image_height: int,
        label: str | None = None,
        alpha: float = 0.5,
        linewidth: int = 2,
        color: str | None = None
) -> None:
    if color is None:
        color = next(_DEFAULT_COLORS_ITERATOR)

    x1, y1, x2, y2 = xyxyn
    x1 = x1 * image_width
    x2 = x2 * image_width
    y1 = y1 * image_height
    y2 = y2 * image_height

    patch_bbox = patches.Rectangle(
        (x1, y1),
        x2 - x1,
        y2 - y1,
        fill=False,
        edgecolor=color,
        linewidth=linewidth,
        alpha=alpha,
        label=label,
    )
    axis.add_patch(patch_bbox)
    # write the label at the top left corner of the bbox
    if label is not None:
        axis.text(x1, y1, label, fontsize=16, color=color)


def draw_arrow(
        axis: plt.Axes,
        start: tuple[float, float],
        end: tuple[float, float],
        image_width: int,
        image_height: int,
        label: str | None = None,
        alpha: float = 0.5,
        linewidth: int = 2,
        use_dashed_line: bool = False,
        color: str | None = None,
) -> None:
    if color is None:
        color = next(_DEFAULT_COLORS_ITERATOR)

    x1, y1 = start
    x2, y2 = end
    x1 = x1 * image_width
    x2 = x2 * image_width
    y1 = y1 * image_height
    y2 = y2 * image_height

    linestyle = "-"
    if use_dashed_line:
        linestyle += "-"

    axis.arrow(x1, y1, x2 - x1, y2 - y1, head_width=25, head_length=25, fc=color, ec=color, alpha=alpha, label=label,
               linewidth=linewidth, linestyle=linestyle)


def write_text(
        axis: plt.Axes,
        point: tuple[float, float],
        text: str,
        image_width: int,
        image_height: int,
        fontsize: int = 16,
        color: str = "black",
) -> None:
    x, y = point
    x = x * image_width
    y = y * image_height
    axis.text(x, y, text, fontsize=fontsize, color=color)


def get_color_iterator() -> Iterator[str]:
    colors = cycler(
        color=_DEFAULT_COLORS
    )
    color_iterator = itertools.cycle(colors)
    while True:
        yield next(color_iterator)["color"]


_DEFAULT_COLORS_ITERATOR = get_color_iterator()


class LabelColorMapper:
    def __init__(self, labels: list[str]) -> None:
        self._label_to_color = {label: color for label, color in zip(labels, get_color_iterator())}

    def get_color(self, label: str) -> str:
        return self._label_to_color[label]

    def __getitem__(self, label: str) -> str:
        return self.get_color(label)


def create_bbox_figure(
        image: Image.Image,
        bboxes: list[BBox],
        figsize: tuple[int, int] = (10, 10),
) -> plt.Figure:
    fig, ax = plt.subplots(figsize=_get_figsize(image, figsize))
    ax.imshow(image)
    ax.axis("off")

    color_iter = get_color_iterator()
    for bbox in bboxes:
        draw_bounding_box(
            plt.gca(),
            bbox.xyxyn,
            image_width=image.width,
            image_height=image.height,
            color=next(color_iter)
        )

    return fig


def _get_figsize(image: Image.Image, base_figsize: tuple[float, float]) -> tuple[float, float]:
    width, height = image.size

    if width > height:
        return base_figsize[0], base_figsize[1] * height / width

    return base_figsize[0] * width / height, base_figsize[1]


def create_tile_mask_figure(
        image: Image.Image,
        tiles: list[Tile],
        figsize: tuple[int, int] = (10, 10),
) -> plt.Figure:
    fig, ax = plt.subplots(figsize=_get_figsize(image, figsize))
    ax.imshow(image)
    ax.axis("off")

    color_iter = get_color_iterator()
    for tile in tiles:
        draw_polygon(
            plt.gca(),
            tile.polygon,
            image_width=image.width,
            image_height=image.height,
            color=next(color_iter)
        )

    return fig


def create_token_mask_figure(
        image: Image.Image,
        tiles: list[Tile],
        alpha: float = 0.5,
        figsize: tuple[int, int] = (10, 10),
) -> plt.Figure:
    fig, ax = plt.subplots(figsize=_get_figsize(image, figsize))
    ax.imshow(image)
    ax.axis("off")

    one_label_and_one_color_mapper = _create_one_label_and_one_color_mapper()
    for tile in tiles:
        if tile.token is not None:
            label, color = one_label_and_one_color_mapper(tile.token.token_type.value)
            draw_polygon(
                plt.gca(),
                tile.token.polygon,
                image_width=image.width,
                image_height=image.height,
                label=label,
                color=color,
                alpha=alpha
            )

    plt.legend()
    return fig


def _create_one_label_and_one_color_mapper():
    color_iter = get_color_iterator()
    color_per_label = {}

    def _label_color_mapper(label: str) -> tuple[str, str]:
        if label not in color_per_label:
            color_per_label[label] = next(color_iter)
            _return_label = label
        else:
            _return_label = None

        return _return_label, color_per_label[label]

    return _label_color_mapper


def create_neighborhood_figure(
        image: Image.Image,
        board: Board,
        figsize: tuple[int, int] = (10, 10),
        alpha: float = 0.5,
        fontsize: int = 12
) -> plt.Figure:
    fig, ax = plt.subplots(figsize=_get_figsize(image, figsize))
    ax.imshow(image)
    ax.axis("off")

    one_label_and_one_color_mapper = _create_one_label_and_one_color_mapper()

    for tile in board.tiles:
        neighbor_relations = board.get_neighbors(tile)
        write_text(
            plt.gca(),
            tile.center,
            str(len(neighbor_relations)),
            image_width=image.width,
            image_height=image.height,
            color="black",
            fontsize=fontsize,
        )

        for direction, neighbour_tile in neighbor_relations.items():
            label, color = one_label_and_one_color_mapper(direction.value)

            draw_arrow(
                plt.gca(),
                _add_arrow_offset(tile.center, direction),
                _add_arrow_offset(neighbour_tile.center, direction),
                image_width=image.width,
                image_height=image.height,
                color=color,
                alpha=alpha,
                label=label,
                linewidth=1,
                use_dashed_line=True
            )

    return fig


def _add_arrow_offset(point: tuple[float, float], direction: NeighborDirection, scale: float = 0.005) -> tuple[
    float, float]:
    offset_for_direction = {
        NeighborDirection.EAST: (1 * scale, 1 * scale),
        NeighborDirection.WEST: (-1 * scale, -1 * scale),
        NeighborDirection.NORTH_NORTH_EAST: (0.5 * scale, 1 * scale),
        NeighborDirection.NORTH_NORTH_WEST: (-1 * scale, 1 * scale),
        NeighborDirection.SOUTH_SOUTH_EAST: (1 * scale, -1 * scale),
        NeighborDirection.SOUTH_SOUTH_WEST: (1 * scale, -1 * scale),
    }
    offset = offset_for_direction[direction]
    return point[0] + offset[0], point[1] + offset[1]


def create_habitat_figure(
        image: Image.Image,
        board: Board,
        figsize: tuple[int, int] = (10, 10),
        alpha: float = 0.5,
) -> plt.Figure:
    fig, ax = plt.subplots(figsize=_get_figsize(image, figsize))
    ax.imshow(image)
    ax.axis("off")

    one_label_and_one_color_mapper = _create_one_label_and_one_color_mapper()
    points_per_habitat = {habitat_type.value: [] for habitat_type in HabitatType}
    points_per_habitat["unknown"] = []

    for tile in board.tiles:
        habitat_edges = board.get_habitat_edges_for(tile)
        for direction, edge in habitat_edges.items():
            point = average_point(tile.center, board.get_neighbors(tile)[direction].center, w=0.6)

            label = "unknown" if edge is None else edge.value
            points_per_habitat[label].append(point)

        for habitat in tile.habitats:
            label, color = one_label_and_one_color_mapper(habitat.habitat_type.value)
            draw_polygon(
                plt.gca(),
                habitat.polygon,
                image_width=image.width,
                image_height=image.height,
                color=color,
                alpha=alpha,
                label=label
            )

    for habitat_type, points in points_per_habitat.items():
        if len(points) > 0:
            xs = [point[0] * image.width for point in points]
            ys = [point[1] * image.height for point in points]
            marker = "D" if habitat_type == "unknown" else "x"
            plt.scatter(xs, ys, marker=marker, s=20, label=habitat_type)

    plt.legend()
    return fig


def plot_confusion_matrix(
        true_labels: list[str],
        predicted_labels: list[str],
        normalize: str | None = None,

) -> plt.Figure:
    cm = confusion_matrix(true_labels, predicted_labels, normalize=normalize)
    unique_labels = sorted(set(true_labels + predicted_labels))
    cm_df = pd.DataFrame(cm, index=unique_labels, columns=unique_labels)

    fig = plt.figure(figsize=(10, 7))
    sns.heatmap(cm_df, annot=True, fmt='d', cmap='Blues')


    plt.ylabel('True Labels')
    plt.xlabel('Predicted Labels')
    plt.title('Confusion Matrix')

    return fig
