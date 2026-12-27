from __future__ import annotations

import datetime
import os
import shutil
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from dotenv import load_dotenv
from invoke import Context, task

from cascadia_score_calculator.score_calculation.data_models.habitat_type import HabitatType
from cascadia_score_calculator.score_calculation.data_models.token_type import TokenType
from cascadia_score_calculator.utils.io_utils import get_latest_model_path

load_dotenv(override=True)
ROOT_DIR = Path(__file__).parent.absolute()
LABEL_STUDIO_IMAGE_STORAGE_PATH = (ROOT_DIR / "label-studio" / "datasets" / "cascadia").absolute()
DATASETS_DIR = ROOT_DIR / "datasets"
MODEL_DIR = ROOT_DIR / "models"
EVALUATIONS_DIR = ROOT_DIR / "evaluations"
SINGLE_TILE_IMAGE_DATASET_PREFIX = "single_tile_per_image"


def get_cropper_model_path() -> Path:
    model = os.environ["TILE_CROPPER_MODEL_NAME"]
    return get_latest_model_path(model_dir=MODEL_DIR / model) / "weights" / "best.pt"


def get_object_masker_model_path() -> Path:
    model = os.environ["OBJECT_MASKER_MODEL_NAME"]
    return get_latest_model_path(model_dir=MODEL_DIR / model) / "weights" / "best.pt"


def get_habitat_masker_model_path() -> Path:
    model =os.environ["HABITAT_MASKER_MODEL_NAME"]
    return get_latest_model_path(model_dir=MODEL_DIR / model) / "weights" / "best.pt"


@task
def ingest_data(
        c: Context,
        use_high_quality: bool = False,
) -> None:
    input_folder = Path("new_data")
    raw_data_folder = Path(input_folder) / "01_raw"
    output_folder = f"processed_data/{datetime.datetime.now().strftime('%Y-%m-%d-%H-%M-%S')}"

    # ensure raw_data_folder is not empty
    assert len(list(raw_data_folder.glob("*"))) > 0, f"Folder {raw_data_folder} is empty"

    # # fix rotation of images
    fix_rotation_of_image_folder = input_folder / "02_fix_rotation"
    if not fix_rotation_of_image_folder.exists():
        print("Fixing rotation of images ...")
        c.run(f"""
        python scripts/fix_rotation_of_image.py \
            --input_folder {raw_data_folder} \
            --output_folder {fix_rotation_of_image_folder}
        """.strip()
              )

    # Create predictions
    make_predictions_output_folder = input_folder / "03_predictions"
    if not make_predictions_output_folder.exists():
        print("Loading models ...")
        print("-", get_cropper_model_path())
        print("-", get_object_masker_model_path())
        print("-", get_habitat_masker_model_path())
        print("Creating predictions ...")

        c.run(f"""
        python scripts/make_predictions.py \
            --input_folder {fix_rotation_of_image_folder} \
            --output_folder {make_predictions_output_folder} \
            --tile_cropper_model {get_cropper_model_path()} \
            --object_masker_model {get_object_masker_model_path()} \
            --habitat_masker_model {get_habitat_masker_model_path()}
        """.strip()
              )

    # Upload predictions to local label studio
    print("Uploading predictions to local label studio ...")
    c.run(f"""
    python scripts/upload_to_label_studio.py \
    --data_yaml_path {make_predictions_output_folder}/data.yaml \
    --image_storage_path {LABEL_STUDIO_IMAGE_STORAGE_PATH} \
    --is_prediction
    """.strip())

    # Move new_data folder to processed_data_folder
    Path(output_folder).mkdir(parents=True, exist_ok=True)
    shutil.move(input_folder, output_folder)
    (Path(input_folder) / "01_raw").mkdir(parents=True, exist_ok=True)


@task
def export_label_studio_dataset(
        c: Context,
        dataset_name: str = "cascadia_labelstudio",
        transform_to_single_tile: bool = True,
) -> None:
    def _get_latest_version(dataset_name: str) -> int:
        latest_version = 0
        for path in DATASETS_DIR.glob(f"{dataset_name}-*"):
            v = path.name.split("-")[-1]
            if v.isdigit():
                latest_version = max(latest_version, int(v))
        return latest_version

    print("latest version", _get_latest_version(dataset_name))
    version = _get_latest_version(dataset_name) + 1
    output_folder = DATASETS_DIR / f"{dataset_name}-{version}"

    print(f"Exporting dataset to '{output_folder}' ...")
    c.run(f"""
    python scripts/export_dataset_from_label_studio.py \
        --output_folder {output_folder} \
        --label_studio_image_storage {LABEL_STUDIO_IMAGE_STORAGE_PATH} \
        --label_studio_project_names "Tiles" "Habitats" "Objects" \

    """.strip())

    print(f"Checking for duplicate images ...")
    c.run(f"python scripts/check_for_duplicate_images.py --folder {output_folder}")

    if transform_to_single_tile:
        print(f"Transforming dataset to single tile per image ...")
        transform_to_single_tile_per_image_dataset(c, dataset=f"{dataset_name}-{version}")


@task
def transform_to_single_tile_per_image_dataset(
        c: Context,
        dataset: str,
        margin: float = 0.1,
        fully_inside: bool = False,
) -> None:
    dataset_name = f"{dataset}-{SINGLE_TILE_IMAGE_DATASET_PREFIX}-{margin}".replace(".", "_")
    if fully_inside:
        dataset_name += "-fully_inside"
    else:
        dataset_name += "-overlap"

    output_dir = DATASETS_DIR / dataset_name
    dataset_yaml_path = ROOT_DIR / "datasets" / f"{dataset}" / "data.yaml"

    assert dataset_yaml_path.is_file(), f"Path {dataset_yaml_path} is not a file"
    assert dataset_yaml_path.exists(), f"Path {dataset_yaml_path} does not exist"

    cmd = f"python scripts/transform_to_single_tile_per_image_dataset.py --dataset_yaml_path {dataset_yaml_path} --model_path '{get_cropper_model_path()}' --margin {margin} --label tile --output_dir {output_dir}"
    if fully_inside:
        cmd += " --fully_inside"

    c.run(cmd)


@task
def upload_dataset_to_azureml(
        c: Context,
        dataset: str,
) -> None:
    dataset_path = ROOT_DIR / "datasets" / dataset
    assert dataset_path.is_dir(), f"Path {dataset_path} is not a directory"
    c.run(f"python scripts/upload_dataset_on_azureml.py --name {dataset} --path {dataset_path}")


@task
def train_tile_cropper(
        c: Context,
        version: int,
        azureml_version: int = 1,
) -> None:
    c.run(f"""
    python scripts/submit_cropper_job.py \
    --dataset_name "cascadia_labelstudio-{version}" \
    --experiment_name "tile_cropper_small" \
    --dataset_version {azureml_version} \
    --imgsz 960 \
    --epochs 250 \
    --keep_label tile \
    --model_size n \
    --close_mosaic_factor 0.1 \
    --gpu
    """.strip()
          )


@task
def train_object_masker(
        c: Context,
        version: int = 1,
        azureml_version: int = 1,
) -> None:
    c.run(f"""
    python scripts/submit_segmentation_training_job.py \
    --experiment_name "object_masker_small" \
    --dataset_name "cascadia_labelstudio-{version}-single_tile_per_image-0_1-overlap" \
    --dataset_version {azureml_version} \
    --epochs 400 \
    --imgsz 480 \
    --model_size n \
    --close_mosaic_factor 0.25 \
    --gpu \
    --keep_label "tile" \
    --keep_label "arrow" \
    --keep_label "{TokenType.wapiti.value}" \
    --keep_label "{TokenType.hawk.value}" \
    --keep_label "{TokenType.fox.value}" \
    --keep_label "{TokenType.bear.value}" \
    --keep_label "{TokenType.salmon.value}"
    """.strip()
          )


@task
def train_habitat_masker(
        c: Context,
        version: int,
        azureml_version: int = 1,
) -> None:
    c.run(f"""
    python scripts/submit_segmentation_training_job.py \
    --experiment_name "habitat_masker_small" \
    --dataset_name "cascadia_labelstudio-{version}-single_tile_per_image-0_1-overlap" \
    --dataset_version {azureml_version} \
    --epochs 400 \
    --imgsz 480 \
    --model_size n \
    --close_mosaic_factor 0.25 \
    --gpu \
    --keep_label "{HabitatType.FOREST.value}" \
    --keep_label "{HabitatType.RIVER.value}" \
    --keep_label "{HabitatType.WETLAND.value}" \
    --keep_label "{HabitatType.PRAIRIE.value}" \
    --keep_label "{HabitatType.MOUNTAIN.value}"
    """.strip()
          )


@task
def download_model(
        c: Context,
        model: str,
) -> None:
    c.run(f"""
    python scripts/download_model.py \
    --model "{model}" \
    --output_folder "{MODEL_DIR}"
    """.strip()
          )


@task
def download_all_models(
        c: Context,
) -> None:
    model_names = [
        os.environ["TILE_CROPPER_MODEL_NAME"],
        os.environ["OBJECT_MASKER_MODEL_NAME"],
        os.environ["HABITAT_MASKER_MODEL_NAME"]
    ]

    with ThreadPoolExecutor() as executor:
        # Submit tasks to the executor.
        futures = [executor.submit(download_model, c, model_name) for model_name in model_names]

        # Wait for all futures to complete.
        for future in futures:
            future.result()


@task
def evaluate(
        c: Context,
):
    dataset_folder = DATASETS_DIR / "cascadia-scoring"
    output_folder = EVALUATIONS_DIR / datetime.datetime.now().strftime("%Y-%m-%d-%H-%M-%S")
    c.run(f"""
    python scripts/evaluate_scoring.py \
    --dataset_folder "{dataset_folder}" \
    --output_folder "{output_folder}" \
    --tile_cropper_model "{get_cropper_model_path()}" \
    --object_masker_model "{get_object_masker_model_path()}" \
    --habitat_masker_model "{get_habitat_masker_model_path()}"
    """.strip()
          )


@task
def start_prediction_visualizer(
        c: Context,
):
    c.run("streamlit run ui/prediction_visualizer.py")


@task
def export_onnx_models(
        c: Context,
) -> None:
    """Put all models the site needs into the frontend."""
    output_folder = ROOT_DIR.parent / "frontend" / "public" / "onnx"
    output_folder.mkdir(parents=True, exist_ok=True)
    for graph in ("mask.onnx", "nms.onnx"):
        shutil.copy(ROOT_DIR / "onnx_yolov8_components" / graph, output_folder / graph)

    c.run(f"""
    python scripts/export_models.py \
        --output_folder "{output_folder}" \
        --tile_cropper_model "{get_cropper_model_path()}" \
        --object_masker_model "{get_object_masker_model_path()}" \
        --habitat_masker_model "{get_habitat_masker_model_path()}"
    """.strip())


@task(help={"export": "export the .pt models first, --no-export releases the files that are in the frontend now"})
def release_models(
        c: Context,
        export: bool = True,
) -> None:
    """Check the models, publish them as a GitHub release and point the site at it."""
    if export:
        export_onnx_models(c)
    c.run(f'python scripts/release_models.py "{DATASETS_DIR / "cascadia-scoring" / "images"}"', pty=True)
