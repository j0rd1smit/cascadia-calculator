from PIL import Image

from cascadia_score_calculator.perception.bbox import BBox
from cascadia_score_calculator.perception.cropped_mask_prediction import CroppedMaskPrediction
from cascadia_score_calculator.perception.cropper import Cropper
from cascadia_score_calculator.perception.segmentation_model import ABCSegmentationModel


class CroppedImageSegmentationModel:
    def __init__(
            self,
            cropper: Cropper,
            segmentation_model: ABCSegmentationModel,
            crop_label: str,

    ) -> None:
        self.cropper = cropper
        self.segmentation_model = segmentation_model
        self.crop_label = crop_label

    # def predict(
    #         self,
    #         image: Image.Image,
    #         margin: float = 0.1,
    #         on_mask_prediction: Callable[[CroppedMaskPrediction], None] = None
    # ) -> list[CroppedMaskPrediction]:
    #     bboxes = self.cropper(image, margin=margin, labels=[self.crop_label])
    #     cropped_images = [bbox.crop(image) for bbox in bboxes]
    #     all_mask_prediction = self.segmentation_model.predict_batch(cropped_images)
    #
    #     cropped_mask_predictions = []
    #     for bbox, mask_predictions in zip(bboxes, all_mask_prediction):
    #         cropped_mask_prediction = CroppedMaskPrediction(bbox, mask_predictions)
    #
    #         containment_mask = cropped_mask_prediction.get_center_most_mask_with(self.crop_label)
    #         if containment_mask is None:
    #             print(
    #                 f"[WARNING] No mask prediction found for `label` {self.crop_label} in the center of the cropped image.")
    #             continue
    #
    #         # Does not mutate the containment_mask to a convex hull
    #         # only used during within operation
    #         containment_mask = containment_mask.to_convex_hull()
    #         cropped_mask_prediction = cropped_mask_prediction.with_predictions_within(containment_mask)
    #
    #         cropped_mask_predictions.append(cropped_mask_prediction)
    #
    #         if on_mask_prediction is not None:
    #             on_mask_prediction(cropped_mask_prediction)
    #
    #     return cropped_mask_predictions

    def predict(
            self,
            image: Image.Image,
            margin: float = 0.1,
    ) -> list[CroppedMaskPrediction]:
        bboxes = self.cropper(image, margin=margin, labels=[self.crop_label])
        cropped_mask_predictions = []

        for bbox in bboxes:
            cropped_mask_prediction = self._predict_cropped_mask_prediction(image, bbox)
            cropped_mask_predictions.append(cropped_mask_prediction)


        return cropped_mask_predictions

    def _predict_cropped_mask_prediction(self, image: Image.Image, bbox: BBox) -> CroppedMaskPrediction | None:
        cropped_image = bbox.crop(image)
        mask_predictions = self.segmentation_model.predict(cropped_image)
        cropped_mask_prediction = CroppedMaskPrediction(bbox, mask_predictions)

        containment_mask = cropped_mask_prediction.get_center_most_mask_with(self.crop_label)
        if containment_mask is None:
            print(
                f"[WARNING] No mask prediction found for `label` {self.crop_label} in the center of the cropped image.")
            return None

        # Does not mutate the containment_mask to a convex hull
        # only used during within operation
        containment_mask = containment_mask.to_convex_hull()
        cropped_mask_prediction = cropped_mask_prediction.with_predictions_within(containment_mask)

        return cropped_mask_prediction
