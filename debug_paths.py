#!/usr/bin/env python3
"""
Debug script to check file paths and FFmpeg installation
"""

import os
import subprocess

def check_file_exists(file_path, file_type):
    """Check if file exists and print status"""
    print(f"Checking {file_type}: {file_path}")
    if os.path.exists(file_path):
        print(f"  ✅ {file_type} exists")
        return True
    else:
        print(f"  ❌ {file_type} NOT FOUND")
        return False

def check_ffmpeg(ffmpeg_path):
    """Check FFmpeg installation"""
    print(f"\nChecking FFmpeg installation: {ffmpeg_path}")
    
    ffmpeg_exe = os.path.join(ffmpeg_path, "ffmpeg.exe")
    ffprobe_exe = os.path.join(ffmpeg_path, "ffprobe.exe")
    
    print(f"Looking for: {ffmpeg_exe}")
    print(f"Looking for: {ffprobe_exe}")
    
    if os.path.exists(ffmpeg_exe):
        print("  ✅ ffmpeg.exe found")
    else:
        print("  ❌ ffmpeg.exe NOT FOUND")
    
    if os.path.exists(ffprobe_exe):
        print("  ✅ ffprobe.exe found")
        
        # Test ffprobe
        try:
            result = subprocess.run([ffprobe_exe, "-version"], 
                                  capture_output=True, text=True, timeout=5)
            if result.returncode == 0:
                print("  ✅ ffprobe works correctly")
            else:
                print("  ❌ ffprobe failed to run")
        except Exception as e:
            print(f"  ❌ ffprobe error: {e}")
    else:
        print("  ❌ ffprobe.exe NOT FOUND")

def main():
    print("=== MuseTalk File Path Debug ===")
    
    # =========================
    # UPDATE THESE PATHS TO YOUR ACTUAL FILES
    # =========================
    
    video_path = "data/video/your_video.mp4"      # UPDATE THIS
    audio_path = "data/audio/your_audio.wav"      # UPDATE THIS
    ffmpeg_path = "C:/ffmpeg/bin"                 # UPDATE THIS
    
    print(f"Current working directory: {os.getcwd()}")
    print()
    
    # Check files
    video_ok = check_file_exists(video_path, "Video file")
    audio_ok = check_file_exists(audio_path, "Audio file")
    
    # Check FFmpeg
    check_ffmpeg(ffmpeg_path)
    
    print("\n=== Summary ===")
    if video_ok and audio_ok:
        print("✅ All files found - you can proceed with processing")
    else:
        print("❌ Missing files - please update the paths in this script")
        print("\nTo find your files:")
        print("1. Put your video and audio files in the MuseTalk folder")
        print("2. Or provide full paths like: C:/Users/samia/Videos/myvideo.mp4")
    
    print(f"\nExample correct paths:")
    print(f'video_path = "my_video.mp4"  # if file is in MuseTalk folder')
    print(f'audio_path = "my_audio.wav"  # if file is in MuseTalk folder')
    print(f'# OR')
    print(f'video_path = "C:/Users/samia/Desktop/my_video.mp4"')
    print(f'audio_path = "C:/Users/samia/Desktop/my_audio.wav"')

if __name__ == "__main__":
    main()