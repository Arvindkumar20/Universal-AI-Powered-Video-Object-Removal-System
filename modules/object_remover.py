
import cv2
import numpy as np


class ObjectRemover:

    def __init__(self, radius=5):
        self.radius = radius

    def create_mask_from_box(self, frame, box):

        height, width = frame.shape[:2]
        x, y, w, h = [int(v) for v in box]

        # Add some padding around tracked object
        pad = 10

        x1 = max(0, x - pad)
        y1 = max(0, y - pad)
        x2 = min(width, x + w + pad)
        y2 = min(height, y + h + pad)

        mask = np.zeros((height, width), np.uint8)

        if x2 - x1 < 2 or y2 - y1 < 2:
            return mask

        grabcut_mask = np.zeros((height, width), np.uint8)

        background_model = np.zeros((1, 65), np.float64)
        foreground_model = np.zeros((1, 65), np.float64)

        rect = (
            x1,
            y1,
            x2 - x1,
            y2 - y1
        )

        try:
            cv2.grabCut(
                frame,
                grabcut_mask,
                rect,
                background_model,
                foreground_model,
                3,
                cv2.GC_INIT_WITH_RECT
            )

            mask = np.where(
                (grabcut_mask == cv2.GC_FGD) |
                (grabcut_mask == cv2.GC_PR_FGD),
                255,
                0
            ).astype(np.uint8)

        except cv2.error:
            cv2.rectangle(
                mask,
                (x1, y1),
                (x2, y2),
                255,
                -1
            )

        return mask

    def remove_object(self, frame, mask):

        if mask is None:
            return frame

        binary_mask = np.where(
            mask > 0,
            255,
            0
        ).astype(np.uint8)

        kernel = np.ones((3, 3), np.uint8)

        expanded_mask = cv2.dilate(
            binary_mask,
            kernel,
            iterations=1
        )

        cleaned_frame = cv2.inpaint(
            frame,
            expanded_mask,
            self.radius,
            cv2.INPAINT_TELEA
        )

        return cleaned_frame
