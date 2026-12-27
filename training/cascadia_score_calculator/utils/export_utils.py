from cascadia_score_calculator.perception.cropped_mask_prediction import CroppedMaskPrediction



def to_yolo_format(masked_predictions: list[CroppedMaskPrediction], labels: list[str], downsample: bool = True) -> str:
    yolo_format = []
    for masked_prediction in masked_predictions:
        for mask_prediction in masked_prediction.mask_predictions_original_image:
            if mask_prediction.label not in labels:
                raise ValueError(f"Label {mask_prediction.label} not in labels {labels}")

            label = labels.index(mask_prediction.label)
            if downsample:
                masked_prediction = mask_prediction.to_downsampled()

            flat_polygon = [coord for point in masked_prediction.polygon for coord in point]
            yolo_format.append(f"{label} {' '.join(map(str, flat_polygon))}")


    return "\n".join(yolo_format)