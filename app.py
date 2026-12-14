from pathlib import Path
import tempfile
import time
import uuid

import cv2
import numpy as np
import streamlit as st
from PIL import Image
from streamlit_drawable_canvas import st_canvas

from modules.object_remover import ObjectRemover
from modules.object_tracker import ObjectTracker
from modules.video_exporter import VideoExporter
from modules.audio_merger import AudioMerger


st.set_page_config(page_title="Video Object Remover", page_icon="🎬", layout="wide")

st.markdown("""
<style>
  .block-container {max-width: 1180px; padding-top: 2rem;}
  [data-testid="stMetric"] {background:#111827; border:1px solid #263244; padding:1rem; border-radius:14px;}
  .hero {padding:1.5rem 1.7rem; border-radius:18px; background:linear-gradient(120deg,#172554,#111827 70%); border:1px solid #263244; margin-bottom:1.2rem;}
  .hero h1 {margin:0 0 .35rem 0;}
  .hint {color:#9ca3af;}
</style>
<div class="hero"><h1>🎬 Video Object Remover</h1>
<div class="hint">Upload a video, mark the object you want removed, then download the processed video.</div></div>
""", unsafe_allow_html=True)

# A short first visit walkthrough explains the controls before the user starts.
if "tour_open" not in st.session_state:
    st.session_state.tour_open = True
    st.session_state.tour_step = 0

tour_steps = [
    ("1 / 4 · Upload", "Use **Upload your video** below and choose a video from your device. The duration, resolution and FPS will appear after it loads."),
    ("2 / 4 · Select", "The large preview shows the first frame. Click and drag a rectangle around the object you want removed. Keep the box snug around the object."),
    ("3 / 4 · Remove", "Once a box is drawn, **Remove selected object** becomes active. Click it to process the video. The progress bar shows processed frames and the percentage completed."),
    ("4 / 4 · Download", "When processing finishes, review the result in the preview and click **Download processed video** to save it to your device."),
]

tour_col, help_col = st.columns([5, 1])
with help_col:
    if st.button("Show guide", help="Open the getting started walkthrough"):
        st.session_state.tour_open = True
        st.session_state.tour_step = 0
with tour_col:
    if st.session_state.tour_open:
        with st.container(border=True):
            title, body = tour_steps[st.session_state.tour_step]
            st.markdown(f"### Quick guide · {title}")
            st.write(body)
            nav1, nav2, nav3 = st.columns([1, 1, 5])
            with nav1:
                if st.button("← Back", disabled=st.session_state.tour_step == 0, key="tour_back"):
                    st.session_state.tour_step -= 1
                    st.rerun()
            with nav2:
                if st.session_state.tour_step < len(tour_steps) - 1:
                    if st.button("Next →", type="primary", key="tour_next"):
                        st.session_state.tour_step += 1
                        st.rerun()
                elif st.button("Got it", type="primary", key="tour_done"):
                    st.session_state.tour_open = False
                    st.rerun()

uploaded = st.file_uploader("Upload your video", type=["mp4", "mov", "avi", "mkv", "webm"])

if uploaded:
    # A stable per-upload working directory keeps source and result available for download.
    if st.session_state.get("upload_name") != (uploaded.name, uploaded.size):
        work_dir = Path(tempfile.gettempdir()) / "video_object_remover" / uuid.uuid4().hex
        work_dir.mkdir(parents=True, exist_ok=True)
        source_path = work_dir / (Path(uploaded.name).stem + Path(uploaded.name).suffix.lower())
        source_path.write_bytes(uploaded.getvalue())
        st.session_state.update(upload_name=(uploaded.name, uploaded.size), work_dir=str(work_dir), source_path=str(source_path), result_path=None, selection=None)

    source_path = Path(st.session_state.source_path)
    cap = cv2.VideoCapture(str(source_path))
    if not cap.isOpened():
        st.error("This video could not be opened. Try an MP4 or MOV file.")
        st.stop()
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = cap.get(cv2.CAP_PROP_FPS) or 0
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    duration = total_frames / fps if fps else 0
    ok, first_frame = cap.read()
    cap.release()
    if not ok:
        st.error("Could not read the first frame of this video.")
        st.stop()

    c1, c2, c3 = st.columns(3)
    c1.metric("Video duration", f"{duration:.1f} sec")
    c2.metric("Resolution", f"{width} × {height}")
    c3.metric("Frame rate", f"{fps:.2f} FPS" if fps else "Unknown")

    st.subheader("1. Select the object")
    st.caption("Draw a box around the object in the preview. Keep the box close to the object for cleaner results.")
    rgb = cv2.cvtColor(first_frame, cv2.COLOR_BGR2RGB)
    preview = Image.fromarray(rgb)
    display_width = min(850, width)
    display_height = max(1, round(height * display_width / width))
    canvas = st_canvas(
        fill_color="rgba(99, 102, 241, 0.20)", stroke_color="#818cf8", stroke_width=3,
        background_image=preview, height=display_height, width=display_width,
        drawing_mode="rect", key=f"canvas-{st.session_state.upload_name}",
        initial_drawing=st.session_state.get("selection"),
    )

    objects = canvas.json_data.get("objects", []) if canvas.json_data else []
    selected_box = objects[-1] if objects else None
    if selected_box:
        st.session_state.selection = canvas.json_data

    if st.button("Remove selected object", type="primary", disabled=selected_box is None, use_container_width=True):
        scale_x = width / display_width
        scale_y = height / display_height
        x = max(0, int(selected_box["left"] * scale_x))
        y = max(0, int(selected_box["top"] * scale_y))
        box_w = min(width - x, int(selected_box["width"] * scale_x))
        box_h = min(height - y, int(selected_box["height"] * scale_y))
        if box_w < 2 or box_h < 2:
            st.error("Draw a larger selection around the object.")
            st.stop()

        output_dir = Path(st.session_state.work_dir)
        silent_path = output_dir / "processed_silent.mp4"
        final_path = output_dir / "processed_video.mp4"
        progress = st.progress(0, text="Preparing video…")
        progress_detail = st.empty()
        status = st.empty()
        tracker = ObjectTracker()
        remover = ObjectRemover(radius=5)
        cap = cv2.VideoCapture(str(source_path))
        ok, frame = cap.read()
        mask = np.zeros((height, width), dtype=np.uint8)
        cv2.rectangle(mask, (x, y), (x + box_w, y + box_h), 255, -1)

        try:
            initialized = ok and tracker.initialize(frame, mask)
        except Exception as error:
            cap.release()
            st.error(f"Could not start object tracking: {error}")
            st.info("If OpenCV was already installed, run `pip install -r requirements.txt` and restart Streamlit.")
            st.stop()
        if not initialized:
            cap.release()
            st.error("Could not initialize object tracking. Please try a tighter selection.")
            st.stop()

        exporter = VideoExporter(silent_path, fps or 30, width, height)
        frame_number = 0
        started_at = time.monotonic()
        try:
            while True:
                if frame_number == 0:
                    cleaned = remover.remove_object(frame, mask)
                else:
                    ok, frame = cap.read()
                    if not ok:
                        break
                    tracked, tracked_box = tracker.update(frame)
                    if tracked:
                        current_mask = remover.create_mask_from_box(frame, tracked_box)
                        cleaned = remover.remove_object(frame, current_mask)
                    else:
                        cleaned = frame.copy()
                exporter.write(cleaned)
                frame_number += 1
                percent = min(frame_number / max(total_frames, 1), 1.0)
                elapsed = time.monotonic() - started_at
                eta_seconds = elapsed / frame_number * max(total_frames - frame_number, 0)
                progress.progress(percent, text=f"Object removal: {percent * 100:.1f}% complete")
                progress_detail.markdown(
                    f"**{frame_number:,} / {total_frames:,} frames processed**  ·  "
                    f"{percent * 100:.1f}% of video  ·  "
                    f"Elapsed {elapsed:.0f}s  ·  About {eta_seconds:.0f}s remaining"
                )
        finally:
            cap.release()
            exporter.close()

        status.caption("Finishing video and preserving the original audio…")
        audio_ok = AudioMerger.merge_audio(source_path, silent_path, final_path)
        if not audio_ok:
            # The processed image stream is still usable on machines without FFmpeg.
            final_path = silent_path
        st.session_state.result_path = str(final_path)
        progress.progress(1.0, text="Video is ready")
        progress_detail.markdown(f"**{frame_number:,} / {frame_number:,} frames processed**  ·  100% complete")
        status.empty()
        st.success(f"Done — processed {frame_number:,} frames at {width} × {height}.")
        if not audio_ok:
            st.info("FFmpeg was unavailable, so this download has no audio.")

    result_path = st.session_state.get("result_path")
    if result_path and Path(result_path).exists():
        st.subheader("2. Download your video")
        st.video(result_path)
        with open(result_path, "rb") as video_file:
            st.download_button("Download processed video", data=video_file, file_name=f"{source_path.stem}_processed.mp4", mime="video/mp4", type="primary", use_container_width=True)
        st.caption("Output keeps the source resolution and frame rate. The removed area is reconstructed, so those pixels will look different from the original.")
else:
    st.info("Choose a video to get started. Your source resolution and frame rate will be shown before processing.")
