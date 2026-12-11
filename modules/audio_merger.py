
import subprocess
from pathlib import Path


class AudioMerger:

    @staticmethod
    def merge_audio(original_video, processed_video, output_video):

        original_video = str(Path(original_video))
        processed_video = str(Path(processed_video))
        output_video = str(Path(output_video))

        command = [
            "ffmpeg",
            "-y",
            "-i", processed_video,
            "-i", original_video,
            "-map", "0:v:0",
            "-map", "1:a?",
            "-c:v", "copy",
            "-c:a", "copy",
            "-shortest",
            output_video
        ]

        result = subprocess.run(
            command,
            capture_output=True,
            text=True
        )

        if result.returncode == 0:
            print("Original audio merged successfully!")
            return True

        print("FFmpeg error:")
        print(result.stderr)

        return False
