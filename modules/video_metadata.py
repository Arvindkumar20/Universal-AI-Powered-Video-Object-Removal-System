
import cv2


class VideoMetadata:

    def __init__(self, video_path):

        self.cap = cv2.VideoCapture(str(video_path))

        if not self.cap.isOpened():
            raise RuntimeError("Cannot open video!")

        self.width = int(
            self.cap.get(cv2.CAP_PROP_FRAME_WIDTH)
        )

        self.height = int(
            self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT)
        )

        self.fps = self.cap.get(
            cv2.CAP_PROP_FPS
        )

        self.total_frames = int(
            self.cap.get(cv2.CAP_PROP_FRAME_COUNT)
        )

        self.duration = (
            self.total_frames / self.fps
            if self.fps > 0 else 0
        )

    def display(self):

        print("\nOriginal Video Properties")
        print("-------------------------")
        print("Resolution:", self.width, "x", self.height)
        print("FPS:", self.fps)
        print("Total Frames:", self.total_frames)
        print("Duration:", round(self.duration, 2), "seconds")

    def close(self):
        self.cap.release()
