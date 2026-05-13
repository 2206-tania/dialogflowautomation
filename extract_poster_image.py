import subprocess

def extract_first_frame(video_path, output_image_path):
    """
    Extracts the first frame of a video and saves it as a high-quality image.

    :param video_path: Path to the input video file.
    :param output_image_path: Path to save the output image file.
    """
    command = [
        'ffmpeg',
        '-i', video_path,
        '-vf', 'select=eq(n\,0)',
        '-vsync', 'vfr',
        '-frames:v', '1',
        output_image_path
    ]
    
    subprocess.run(command, check=True)


