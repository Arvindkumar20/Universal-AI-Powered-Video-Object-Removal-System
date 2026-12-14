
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

        # Tracker constructors moved between OpenCV builds/versions. Prefer
        # CSRT, then fall back to MIL, which is included in more basic builds.
        constructors = []
        for namespace in (cv2, getattr(cv2, "legacy", None)):
            if namespace is None:
                continue
            for name in ("TrackerCSRT_create", "TrackerKCF_create", "TrackerMIL_create"):
                constructor = getattr(namespace, name, None)
                if constructor is not None:
                    constructors.append((name, constructor))

        if not constructors:
            raise RuntimeError(
                "No compatible OpenCV object tracker is installed. "
                "Install the project dependencies with: pip install -r requirements.txt"
            )

        errors = []
        for tracker_name, constructor in constructors:
            try:
                self.tracker = constructor()
                initialized = self.tracker.init(frame, (x, y, w, h))
                if initialized is False:
                    raise RuntimeError(f"{tracker_name} could not initialize the selection")
                print("Tracker initialized:", tracker_name, (x, y, w, h))
                return True
            except Exception as error:
                errors.append(f"{tracker_name}: {error}")
                self.tracker = None

        raise RuntimeError("Could not initialize an OpenCV tracker. " + "; ".join(errors))

    def update(self, frame):

        if self.tracker is None:
            return False, None

        success, box = self.tracker.update(frame)

        return success, box
