
import cv2
from pathlib import Path


class VideoExporter:

    def __init__(self, output_path, fps, width, height):

        self.output_path = str(output_path)

        Path(self.output_path).parent.mkdir(
            parents=True,
            exist_ok=True
        )

        fourcc = cv2.VideoWriter_fourcc(*"mp4v")

        self.writer = cv2.VideoWriter(
            self.output_path,
            fourcc,
            fps,
            (width, height)
        )

        if not self.writer.isOpened():
            raise RuntimeError("Video writer could not be opened!")

    def write(self, frame):
        self.writer.write(frame)

    def close(self):
        self.writer.release()
        print("Processed video saved:", self.output_path)
