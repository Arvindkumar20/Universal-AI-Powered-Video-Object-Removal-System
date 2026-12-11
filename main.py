
import cv2
from pathlib import Path

from modules.object_selector import ObjectSelector
from modules.object_tracker import ObjectTracker
from modules.object_remover import ObjectRemover
from modules.video_exporter import VideoExporter
from modules.video_metadata import VideoMetadata
from modules.audio_merger import AudioMerger


# ==================================
# CONFIGURATION
# ==================================

INPUT_VIDEO = "videos/input.mp4"

OUTPUT_DIR = Path("output")
OUTPUT_DIR.mkdir(exist_ok=True)

SILENT_VIDEO = OUTPUT_DIR / "processed_silent.mp4"
FINAL_VIDEO = OUTPUT_DIR / "final_video.mp4"


# ==================================
# READ ORIGINAL VIDEO PROPERTIES
# ==================================

metadata = VideoMetadata(INPUT_VIDEO)
metadata.display()

cap = cv2.VideoCapture(INPUT_VIDEO)

success, first_frame = cap.read()

if not success:
    print("Video could not be read!")
    cap.release()
    metadata.close()
    exit()


# ==================================
# SELECT OBJECT
# ==================================

selector = ObjectSelector()
initial_mask = selector.select_object(first_frame)

if initial_mask is None:
    print("Selection cancelled!")
    cap.release()
    metadata.close()
    exit()


# ==================================
# INITIALIZE TRACKER
# ==================================

tracker = ObjectTracker()

if not tracker.initialize(first_frame, initial_mask):
    print("Tracker initialization failed!")
    cap.release()
    metadata.close()
    exit()


# ==================================
# INITIALIZE REMOVER AND EXPORTER
# ==================================

remover = ObjectRemover(radius=5)

exporter = VideoExporter(
    SILENT_VIDEO,
    metadata.fps,
    metadata.width,
    metadata.height
)


# ==================================
# PROCESS FIRST FRAME
# ==================================

cleaned_frame = remover.remove_object(
    first_frame,
    initial_mask
)

exporter.write(cleaned_frame)

cv2.imshow("Original Video", first_frame)
cv2.imshow("Cleaned Video", cleaned_frame)

print("\nProcessing video...")


# ==================================
# PROCESS REMAINING FRAMES
# ==================================

frame_number = 1

while True:

    success, frame = cap.read()

    if not success:
        break

    tracked, box = tracker.update(frame)

    if tracked:

        current_mask = remover.create_mask_from_box(
            frame,
            box
        )

        cleaned_frame = remover.remove_object(
            frame,
            current_mask
        )

    else:
        print("Tracking lost at frame:", frame_number)

        # Preserve frame count and duration
        cleaned_frame = frame.copy()

    exporter.write(cleaned_frame)

    cv2.imshow("Universal Object Removal", cleaned_frame)

    frame_number += 1

    if frame_number % 100 == 0:
        print("Processed frames:", frame_number)

    if cv2.waitKey(1) & 0xFF == 27:
        print("Processing stopped by user.")
        break


# ==================================
# RELEASE RESOURCES
# ==================================

exporter.close()
cap.release()
metadata.close()
cv2.destroyAllWindows()


# ==================================
# MERGE ORIGINAL AUDIO
# ==================================

print("\nMerging original audio...")

audio_success = AudioMerger.merge_audio(
    INPUT_VIDEO,
    SILENT_VIDEO,
    FINAL_VIDEO
)

if audio_success:
    print("\nSUCCESS!")
    print("Final video:", FINAL_VIDEO)
else:
    print("\nVideo processed, but audio merging failed.")
    print("Silent video:", SILENT_VIDEO)

