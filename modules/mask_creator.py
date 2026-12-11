
import cv2
import numpy as np


class MaskCreator:

    def create_logo_mask(self, frame):

        height, width = frame.shape[:2]

        # Coordinates based on 1280x720 reference
        scale_x = width / 1280
        scale_y = height / 720

        original_points = [
            (1160, 572),
            (1166, 585),
            (1175, 591),
            (1189, 600),
            (1175, 609),
            (1166, 616),
            (1160, 630),
            (1154, 616),
            (1145, 609),
            (1131, 600),
            (1145, 591),
            (1154, 585)
        ]

        points = [
            (
                int(x * scale_x),
                int(y * scale_y)
            )
            for x, y in original_points
        ]

        mask = np.zeros(
            (height, width),
            dtype=np.uint8
        )

        cv2.fillPoly(
            mask,
            [np.array(points, dtype=np.int32)],
            255
        )

        # Slightly expand mask to cover logo edges
        kernel = np.ones((3, 3), np.uint8)

        mask = cv2.dilate(
            mask,
            kernel,
            iterations=2
        )

        return mask
