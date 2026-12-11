
import cv2

from modules.mask_creator import MaskCreator
from modules.object_remover import ObjectRemover


class VideoProcessor:

    def __init__(self):
        self.mask_engine = MaskCreator()
        self.remover = ObjectRemover()

    def process_video(self, input_path, output_path):

        cap = cv2.VideoCapture(input_path)

        if not cap.isOpened():
            raise ValueError("Cannot open input video")

        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        fps = cap.get(cv2.CAP_PROP_FPS)

        total_frames = int(
            cap.get(cv2.CAP_PROP_FRAME_COUNT)
        )

        fourcc = cv2.VideoWriter_fourcc(*"mp4v")

        writer = cv2.VideoWriter(
            output_path,
            fourcc,
            fps,
            (width, height)
        )

        if not writer.isOpened():
            cap.release()
            raise ValueError("Cannot create output video")

        frame_number = 0

        try:
            while True:

                success, frame = cap.read()

                if not success:
                    break

                # Create logo mask
                mask = self.mask_engine.create_logo_mask(
                    frame
                )

                # Remove logo
                cleaned_frame = self.remover.remove_object(
                    frame, mask
                )

                writer.write(cleaned_frame)

                frame_number += 1

                if frame_number % 100 == 0:
                    print(
                        f"Processed: {frame_number}/{total_frames}"
                    )

        finally:
            cap.release()
            writer.release()

        print("\nVideo processing completed!")
        print("Total frames:", frame_number)
        print("Output:", output_path)
