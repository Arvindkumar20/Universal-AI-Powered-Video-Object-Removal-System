import cv2
class FrameExtractor:
    def __init__(self, video_path):
        self.cap = cv2.VideoCapture(video_path)
        if not self.cap.isOpened():
            raise ValueError("Unable to open video!")
    def read_frame(self):
            success, frame = self.cap.read()
            if success:
                return frame
            return None
    def release(self):
            self.cap.release()
            