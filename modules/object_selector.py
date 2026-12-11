
import cv2
import numpy as np


class ObjectSelector:

    def __init__(self):
        self.selected_point = None

    def mouse_callback(self, event, x, y, flags, param):
        if event == cv2.EVENT_LBUTTONDOWN:
            self.selected_point = (x, y)
            print(f"Selected point: X={x}, Y={y}")

    def select_object(self, frame):
        window_name = "Click Object To Select"

        cv2.namedWindow(window_name)
        cv2.setMouseCallback(window_name, self.mouse_callback)

        while True:
            display = frame.copy()

            if self.selected_point:
                cv2.circle(
                    display,
                    self.selected_point,
                    8,
                    (0, 0, 255),
                    -1
                )

            cv2.imshow(window_name, display)

            key = cv2.waitKey(30) & 0xFF

            if key == 13 and self.selected_point:
                break

            if key == 27:
                self.selected_point = None
                break

        cv2.destroyWindow(window_name)

        if self.selected_point is None:
            return None

        return self.create_mask(frame)

    def create_mask(self, frame):

        height, width = frame.shape[:2]
        x, y = self.selected_point

        mask = np.zeros((height, width), np.uint8)

        background_model = np.zeros((1, 65), np.float64)
        foreground_model = np.zeros((1, 65), np.float64)

        # Initial rectangle around clicked point
        rect_width = min(200, width - 2)
        rect_height = min(200, height - 2)

        left = max(1, min(x - rect_width // 2, width - rect_width - 1))
        top = max(1, min(y - rect_height // 2, height - rect_height - 1))

        rect = (
            left,
            top,
            rect_width,
            rect_height
        )

        cv2.grabCut(
            frame,
            mask,
            rect,
            background_model,
            foreground_model,
            5,
            cv2.GC_INIT_WITH_RECT
        )

        final_mask = np.where(
            (mask == cv2.GC_FGD) |
            (mask == cv2.GC_PR_FGD),
            255,
            0
        ).astype("uint8")

        return final_mask
