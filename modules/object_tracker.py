
import cv2


class ObjectTracker:

    def __init__(self):
        self.tracker = None

    def initialize(self, frame, mask):

        # Find object boundary from segmentation mask
        contours, _ = cv2.findContours(
            mask,
            cv2.RETR_EXTERNAL,
            cv2.CHAIN_APPROX_SIMPLE
        )

        if not contours:
            print("Object boundary not found!")
            return False

        # Largest detected region
        largest = max(contours, key=cv2.contourArea)

        x, y, w, h = cv2.boundingRect(largest)

        # Create CSRT tracker
        self.tracker = cv2.TrackerCSRT_create()

        self.tracker.init(
            frame,
            (x, y, w, h)
        )

        print("Tracker initialized:", (x, y, w, h))

        return True 

    def update(self, frame):

        if self.tracker is None:
            return False, None

        success, box = self.tracker.update(frame)

        return success, box
