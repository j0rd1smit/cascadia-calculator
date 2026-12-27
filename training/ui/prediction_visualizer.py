import io
import os
from pathlib import Path
from typing import Any

import streamlit as st
from PIL import Image
from matplotlib import pyplot as plt

from cascadia_score_calculator.perception.cropped_image_segementation_model import CroppedImageSegmentationModel
from cascadia_score_calculator.perception.cropped_mask_prediction import CroppedMaskPrediction
from cascadia_score_calculator.perception.cropper import Cropper
from cascadia_score_calculator.perception.segmentation_model import MultiSegmentationModel
from cascadia_score_calculator.score_calculation.board_parser import parse_board
from cascadia_score_calculator.score_calculation.data_models.habitat_type import HabitatType
from cascadia_score_calculator.score_calculation.score_calculators.bear_score_calculator import bear_score_calculator_a, \
    bear_score_calculator_b, bear_score_calculator_c, bear_score_calculator_d
from cascadia_score_calculator.score_calculation.score_calculators.fox_score_calculator import fox_score_calculator_d, \
    fox_score_calculator_c, fox_score_calculator_b, fox_score_calculator_a
from cascadia_score_calculator.score_calculation.score_calculators.habitat_size_calculator import \
    habitat_size_calculator_for
from cascadia_score_calculator.score_calculation.score_calculators.hawk_score_calculator import hawk_score_calculator_a, hawk_score_calculator_b, \
    hawk_score_calculator_c, hawk_score_calculator_d
from cascadia_score_calculator.score_calculation.score_calculators.salmon_score_calculators import \
    salmon_score_calculator_a, salmon_score_calculator_b, salmon_score_calculator_c, salmon_score_calculator_d
from cascadia_score_calculator.score_calculation.score_calculators.wapiti_score_calculator import wapiti_score_calculator_a, wapiti_score_calculator_b, \
    wapiti_score_calculator_c, wapiti_score_calculator_d
from cascadia_score_calculator.utils.io_utils import get_latest_model_path
from cascadia_score_calculator.utils.visualization_utils import draw_polygon, \
    create_bbox_figure, create_tile_mask_figure, create_token_mask_figure, \
    create_neighborhood_figure, create_habitat_figure

FILE_UPLOADER_KEY = "file_uploader"
IMAGE_KEY = "image"
CROPPED_MASK_PREDICTION_KEY = "cropped_mask_predictions"
BOARD_KEY = "board"
SCORE_KEY = "score"





def main() -> None:
    with st.sidebar:
        st.file_uploader(
            "Choose an image...",
            type=["jpg", "jpeg", "png", "webp"],
            on_change=_on_image_upload,
            key=FILE_UPLOADER_KEY
        )


    image = st.session_state.get(IMAGE_KEY, None)
    if image is None:
        st.write("Please upload an image")
        return

    scores = st.session_state.get(SCORE_KEY, None)
    if scores is not None:
        col1, col2 = st.columns(2)

        with col1:
            st.write("Habitat")
            st.dataframe(scores["habitats"])

        with col2:
            st.write("Animals")
            st.dataframe(scores["animals"])

    raw_image_tab, bbox_tab, tile_tab, token_tab, neighbor_tab, habitat_tab, raw_predictions = st.tabs(
        ["Raw image", "BBox", "Tile", "Token", "Neighbor", "Habitat", "Raw prediction"])

    with raw_image_tab:
        raw_image_tabtab()

    with bbox_tab:
        render_bbox_tab()

    with tile_tab:
        render_tile_mask_tab()

    with token_tab:
        render_token_mask_tab()

    with neighbor_tab:
        render_neighbor_tab()

    with habitat_tab:
        render_habitat_tab()

    with raw_predictions:
        render_raw_predictions_tab()


def raw_image_tabtab() -> None:
    plt.figure(figsize=(10, 10))
    image = st.session_state.get(IMAGE_KEY, None)

    if image is not None:
        plt.imshow(image)
        plt.axis("off")
        st.pyplot(plt)
        plt.close()


def render_bbox_tab() -> None:
    image = st.session_state.get(IMAGE_KEY, None)
    cropped_mask_predictions = st.session_state.get(CROPPED_MASK_PREDICTION_KEY, None)
    if image is None or cropped_mask_predictions is None:
        st.write("Please upload an image")
        return

    figure = create_bbox_figure(image, [cropped_mask_prediction.bbox for cropped_mask_prediction in cropped_mask_predictions])
    st.pyplot(figure)
    plt.close(figure)


def render_tile_mask_tab() -> None:
    image = st.session_state.get(IMAGE_KEY, None)
    board = st.session_state.get(BOARD_KEY, None)
    if image is None or board is None:
        st.write("Please upload an image")
        return


    figure = create_tile_mask_figure(image, board.tiles)
    st.pyplot(figure)
    plt.close(figure)


def render_token_mask_tab() -> None:
    image = st.session_state.get(IMAGE_KEY, None)
    board = st.session_state.get(BOARD_KEY, None)
    if image is None or board is None:
        st.write("Please upload an image")
        return

    figure = create_token_mask_figure(image, board.tiles)
    st.pyplot(figure)
    plt.close(figure)


def render_neighbor_tab() -> None:
    image = st.session_state.get(IMAGE_KEY, None)
    board = st.session_state.get(BOARD_KEY, None)
    if image is None or board is None:
        st.write("Please upload an image")
        return

    figure = create_neighborhood_figure(image, board)
    st.pyplot(figure)
    plt.close(figure)





def render_habitat_tab() -> None:
    image = st.session_state.get(IMAGE_KEY, None)
    board = st.session_state.get(BOARD_KEY, None)
    if image is None or board is None:
        st.write("Please upload an image")
        return

    figure = create_habitat_figure(image, board)
    st.pyplot(figure)
    plt.close(figure)


def render_raw_predictions_tab():
    cropped_mask_predictions = st.session_state.get(CROPPED_MASK_PREDICTION_KEY, None)
    image = st.session_state.get(IMAGE_KEY, None)
    if cropped_mask_predictions is None or image is None:
        st.write("Please upload an image")
        return

    plt.figure(figsize=(10, 10))
    plt.imshow(image)
    for cropped_mask_prediction in cropped_mask_predictions:
        for mask_prediction in cropped_mask_prediction.mask_predictions_original_image:
            draw_polygon(
                plt.gca(),
                mask_prediction.polygon,
                alpha=0.5,
                label=mask_prediction.label,
                image_width=image.width,
                image_height=image.height,
            )

    plt.axis("off")
    st.pyplot(plt)

    for idx, cropped_mask_prediction in enumerate(cropped_mask_predictions):
        st.write(f"Prediction {idx}")
        cropped_image = cropped_mask_prediction.bbox.crop(image)
        plt.figure(figsize=(5, 5))
        plt.imshow(cropped_image)
        for mask_prediction in cropped_mask_prediction.mask_predictions:
            if mask_prediction.label == "tile":
                continue

            draw_polygon(
                plt.gca(),
                mask_prediction.polygon,
                alpha=0.5,
                label=f"{mask_prediction.label}i - {mask_prediction.score:.2f}",
                image_width=cropped_image.width,
                image_height=cropped_image.height
            )
        plt.axis("off")
        plt.legend()
        st.pyplot(plt)
        plt.close()



def _on_image_upload() -> None:
    file_uploader = st.session_state.get(FILE_UPLOADER_KEY, None)
    if file_uploader is None:
        st.session_state[IMAGE_KEY] = None
        return

    bytes_data = file_uploader.getvalue()
    image = Image.open(io.BytesIO(bytes_data))

    st.session_state[IMAGE_KEY] = image

    cropped_mask_predictions = make_predictions(image)
    st.session_state[CROPPED_MASK_PREDICTION_KEY] = cropped_mask_predictions
    st.session_state[SCORE_KEY] = score_calculation(cropped_mask_predictions)


def make_predictions(image: Image) -> list[CroppedMaskPrediction]:
    image = image.copy()
    model = load_model()
    cropped_mask_prediction = model.predict(image, margin=0.1)
    return cropped_mask_prediction


def score_calculation(cropped_mask_predictions: list[CroppedMaskPrediction]) -> dict[str, Any]:
    board = parse_board(cropped_mask_predictions)
    st.session_state[BOARD_KEY] = board

    return {
        "habitats": {
            "forest": habitat_size_calculator_for(board, HabitatType.FOREST),
            "mountain": habitat_size_calculator_for(board, HabitatType.MOUNTAIN),
            "prairie": habitat_size_calculator_for(board, HabitatType.PRAIRIE),
            "river": habitat_size_calculator_for(board, HabitatType.RIVER),
            "wetland": habitat_size_calculator_for(board, HabitatType.WETLAND),
        },
        "animals": {
            "type": ["A", "B", "C", "D"],
            "bear": [bear_score_calculator_a(board), bear_score_calculator_b(board), bear_score_calculator_c(board), bear_score_calculator_d(board)],
            "fox": [fox_score_calculator_a(board), fox_score_calculator_b(board), fox_score_calculator_c(board), fox_score_calculator_d(board)],
            "hawk": [hawk_score_calculator_a(board), hawk_score_calculator_b(board), hawk_score_calculator_c(board), hawk_score_calculator_d(board)],
            "salmon": [salmon_score_calculator_a(board), salmon_score_calculator_b(board), salmon_score_calculator_c(board), salmon_score_calculator_d(board)],
            "wapiti": [wapiti_score_calculator_a(board), wapiti_score_calculator_b(board), wapiti_score_calculator_c(board), wapiti_score_calculator_d(board)],
        }

    }


@st.cache_resource
def load_model() -> CroppedImageSegmentationModel:
    model_dir = Path(__file__).parent.parent / "models"
    cropper_model_path = get_latest_model_path(model_dir=model_dir / os.environ["TILE_CROPPER_MODEL_NAME"]) / "weights" / "best.pt"
    object_masker_path = get_latest_model_path(model_dir=model_dir / os.environ["OBJECT_MASKER_MODEL_NAME"]) / "weights" / "best.pt"
    habitat_masker_path = get_latest_model_path(model_dir=model_dir / os.environ["HABITAT_MASKER_MODEL_NAME"]) / "weights" / "best.pt"

    cropper = Cropper.from_path(cropper_model_path)
    segementation_model = MultiSegmentationModel.from_paths([object_masker_path, habitat_masker_path])
    model = CroppedImageSegmentationModel(cropper, segementation_model, "tile")
    return model


if __name__ == "__main__":
    main()
