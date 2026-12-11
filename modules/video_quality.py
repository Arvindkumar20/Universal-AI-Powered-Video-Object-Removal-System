import cv2
class VideoQuality:

    def __init__(self, video_path):

        self.cap = cv2.VideoCapture(video_path)

        if not self.cap.isOpened():
            raise ValueError("Cannot open video")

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

        self.fourcc = int(
            self.cap.get(cv2.CAP_PROP_FOURCC)
        )

    def get_properties(self):

        return {
            "width": self.width,
            "height": self.height,
            "fps": self.fps,
            "total_frames": self.total_frames,
            "fourcc": self.fourcc
        }

    def release(self):
        self.cap.release()
