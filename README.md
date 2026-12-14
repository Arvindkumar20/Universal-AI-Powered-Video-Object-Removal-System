# 🎬 Universal AI-Powered Video Object Removal System

An AI-powered video object removal system built using **Python, OpenCV, Computer Vision, and FFmpeg**. The project allows users to select an unwanted object in a video, track it across frames, remove it, and reconstruct the background.

The goal is to develop a universal video object removal solution that can work with different videos rather than relying on fixed object coordinates.

## 🚀 Features

- **Click-Based Object Selection:** Select an object directly from a video frame.
- **Object Segmentation:** Generate object masks using OpenCV GrabCut.
- **Object Tracking:** Track selected objects across video frames using CSRT Tracker.
- **Object Removal:** Remove selected objects using OpenCV Inpainting.
- **Background Reconstruction:** Reconstruct the removed region using surrounding pixels.
- **Video Processing:** Process videos frame by frame.
- **Audio Preservation:** Merge the original audio into the processed video using FFmpeg.
- **Video Export:** Export the processed video with the original resolution and FPS settings.

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| OpenCV | Video processing and computer vision |
| NumPy | Image and mask operations |
| GrabCut | Object segmentation |
| CSRT Tracker | Object tracking |
| Inpainting | Object removal and background reconstruction |
| FFmpeg | Audio and video stream processing |

## 📁 Project Structure

```text
Universal_Video_Analyzer/
│
├── main.py
│
├── modules/
│   ├── object_selector.py
│   ├── object_tracker.py
│   ├── object_remover.py
│   ├── audio_merger.py
│   ├── video_exporter.py
│   └── video_metadata.py
│
├── videos/
│   └── input.mp4
│
├── output/
│
├── database/
│
├── .gitignore
├── README.md
└── requirements.txt
```

## ⚙️ Installation

### 1. Clone the repository

```bash
git clone YOUR_REPOSITORY_URL
```

```bash
cd Universal_Video_Analyzer
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the environment

**Windows PowerShell:**

```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Install FFmpeg

Install FFmpeg and ensure that `ffmpeg` is available in your system PATH.

Verify installation:

```bash
ffmpeg -version
```

## 🎯 How to Use

### Browser UI

Install the dependencies and launch the upload interface:

```bash
pip install -r requirements.txt
streamlit run app.py
```

Upload a video, draw a box around the object in the first-frame preview, and choose **Remove selected object**. The page reports frame-by-frame progress and provides an in-page preview and download when processing finishes. The output retains the source resolution and frame rate; FFmpeg is needed to include the original audio.

### Desktop script

1. Place your input video inside the `videos` folder.
2. Name it `input.mp4` or update the video path in `main.py`.
3. Run the application:

```bash
python main.py
```

4. Select the unwanted object by clicking on it.
5. Press Enter to confirm selection.
6. The system generates an object segmentation mask.
7. CSRT tracks the selected object across video frames.
8. GrabCut generates updated masks for subsequent frames.
9. OpenCV Inpainting removes the detected object.
10. FFmpeg merges the original audio into the processed video.

The final output is saved inside the `output` directory.

## 📤 Output

```text
output/
│
├── processed_silent.mp4
└── final_video.mp4
```

- `processed_silent.mp4` — Processed video without audio.
- `final_video.mp4` — Processed video with original audio merged.

## ⚠️ Current Limitations

This project is currently under development.

- GrabCut segmentation may not accurately identify every object.
- CSRT tracking may lose objects during occlusion or rapid movement.
- Inpainting may leave visible artifacts in complex backgrounds.
- Camera movement and changing backgrounds can affect reconstruction.
- The current implementation uses a bounding-box-based segmentation initialization for tracked frames.
- Video codec compatibility depends on the installed OpenCV and FFmpeg builds.

## 🔮 Future Improvements

- AI-based segmentation using advanced deep learning models.
- More robust object tracking.
- Better temporal background reconstruction.
- Video inpainting using deep learning.
- Support for multiple object selection.
- Improved handling of moving cameras.
- Support for more video formats and codecs.
- A user-friendly graphical dashboard.
- Improved video quality and audio-video synchronization.

## 🎓 Learning Objectives

This project explores practical applications of:

- Computer Vision
- Object Detection and Segmentation
- Object Tracking
- Image Inpainting
- Video Frame Processing
- Audio-Video Synchronization
- Artificial Intelligence

## 👨‍💻 Developer

**Arvind Kumar**

Developed as a hands-on learning and experimentation project in Artificial Intelligence and Computer Vision.

---

⭐ If you find this project interesting, consider giving it a star!

**Built with Python, curiosity, and a passion for AI.** 
