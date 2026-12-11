import cv2
from pathlib import Path
class VideoReader:

    def __init__(self, video_path):

        self.video_path = str(video_path)

        if not Path(self.video_path).exists():
            raise FileNotFoundError("Video file not found!")

        self.cap = cv2.VideoCapture(self.video_path)

        if not self.cap.isOpened():
            raise ValueError("Unable to open video!")

    def get_video_info(self):

        fps = self.cap.get(cv2.CAP_PROP_FPS)
        total_frames = int(
            self.cap.get(cv2.CAP_PROP_FRAME_COUNT)
        )

        width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        video_codec = int(self.cap.get(cv2.CAP_PROP_FOURCC))
        video_codec_str = "".join([chr((video_codec >> 8 * i) & 0xFF) for i in range(4)])
        # video_format = self.cap.get(cv2.CAP_PROP_TYPE)
        duration = total_frames / fps if fps > 0 else 0

        return {
            "fps": fps,
            "total_frames": total_frames,
            "width": width,
            "height": height,
            "duration": duration,
            "video_codec": video_codec_str,
            # "video_format": video_format
        }

    def release(self):
        self.cap.release()
