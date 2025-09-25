"""
Run Nina - Complete Solution
1. Prepares video (duplicates to match audio)
2. Updates config
3. Runs MuseTalk
All in one command!
"""

import os
import sys
import cv2
import yaml
import librosa
import numpy as np
import subprocess
from pathlib import Path

def get_video_info(video_path):
    """Get video duration and fps"""
    cap = cv2.VideoCapture(video_path)
    fps = cap.get(cv2.CAP_PROP_FPS)
    frame_count = cap.get(cv2.CAP_PROP_FRAME_COUNT)
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    duration = frame_count / fps if fps > 0 else 0
    cap.release()
    return duration, fps, frame_count, width, height

def get_audio_duration(audio_path):
    """Get audio duration in seconds"""
    try:
        duration = librosa.get_duration(filename=audio_path)
        return duration
    except Exception as e:
        print(f"Error reading audio with librosa: {e}")
        # Fallback method using ffmpeg
        cmd = [
            r"C:\ffmpeg\bin\ffprobe.exe",
            "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            audio_path
        ]
        result = subprocess.run(cmd, capture_output=True, text=True)
        return float(result.stdout.strip())

def duplicate_video_to_match_audio(video_path, audio_path, output_dir="data/video/extended"):
    """
    Duplicate/loop video to match audio duration
    Returns the path to the new extended video
    """
    # Create output directory
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    
    # Get durations
    video_duration, fps, frame_count, width, height = get_video_info(video_path)
    audio_duration = get_audio_duration(audio_path)
    
    print(f"\n📊 Duration Analysis:")
    print(f"  Video: {video_duration:.2f} seconds")
    print(f"  Audio: {audio_duration:.2f} seconds")
    
    # Check if video needs extending
    if video_duration >= audio_duration:
        print(f"✅ Video is already long enough. No duplication needed.")
        return video_path
    
    # Calculate how many times to loop
    loop_times = int(np.ceil(audio_duration / video_duration))
    print(f"\n🔄 Need to loop video {loop_times} times")
    
    # Generate output filename
    video_name = Path(video_path).stem
    output_path = os.path.join(output_dir, f"{video_name}_extended_{int(audio_duration)}s.mp4")
    
    print(f"📹 Creating extended video: {output_path}")
    
    # Reading original video frames
    print("  Reading original video frames...")
    cap = cv2.VideoCapture(video_path)
    frames = []
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        frames.append(frame)
    cap.release()
    
    if not frames:
        raise ValueError(f"Could not read frames from {video_path}")
    
    # Calculate exact frames needed
    frames_needed = int(audio_duration * fps)
    print(f"  Original frames: {len(frames)}")
    print(f"  Frames needed: {frames_needed}")
    
    # Write extended video
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
    
    frame_index = 0
    for i in range(frames_needed):
        frame = frames[frame_index]
        out.write(frame)
        frame_index = (frame_index + 1) % len(frames)
        
        # Progress indicator
        if i % int(fps * 5) == 0:  # Update every 5 seconds
            progress = (i / frames_needed) * 100
            print(f"  Progress: {progress:.1f}%")
    
    out.release()
    
    # Re-encode with FFmpeg for better compatibility
    print("  Optimizing video with FFmpeg...")
    temp_output = output_path.replace('.mp4', '_temp.mp4')
    os.rename(output_path, temp_output)
    
    ffmpeg_cmd = [
        r"C:\ffmpeg\bin\ffmpeg.exe",
        "-i", temp_output,
        "-c:v", "libx264",
        "-preset", "medium",
        "-crf", "23",
        "-pix_fmt", "yuv420p",
        "-y",
        output_path
    ]
    
    result = subprocess.run(ffmpeg_cmd, capture_output=True, text=True)
    
    # Remove temp file
    if os.path.exists(temp_output):
        os.remove(temp_output)
    
    # Verify the output
    new_duration, _, _, _, _ = get_video_info(output_path)
    print(f"\n✅ Extended video created successfully!")
    print(f"  New duration: {new_duration:.2f} seconds")
    print(f"  Saved to: {output_path}")
    
    return output_path

def update_realtime_config(new_video_path, audio_path=None, config_path="configs/inference/realtime.yaml"):
    """
    Update the realtime.yaml config with new video path
    """
    print(f"\n📝 Updating config file: {config_path}")
    
    # Load existing config
    with open(config_path, 'r') as f:
        config = yaml.safe_load(f)
    
    # Update video path
    if 'avator_1' in config:
        old_video = config['avator_1'].get('video_path', 'None')
        config['avator_1']['video_path'] = new_video_path
        print(f"  Old video path: {old_video}")
        print(f"  New video path: {new_video_path}")
        
        # Update audio if provided
        if audio_path:
            config['avator_1']['audio_clips'] = {'audio_0': audio_path}
            print(f"  Audio path: {audio_path}")
    
    # Save updated config
    with open(config_path, 'w') as f:
        yaml.dump(config, f, default_flow_style=False, sort_keys=False)
    
    print(f"✅ Config updated successfully!")
    
    return config

def prepare_video_only():
    """
    Prepare video for MuseTalk (from prepare_video.py main function)
    """
    print("\n" + "="*60)
    print("🎭 MUSETALK VIDEO PREPARATION TOOL")
    print("="*60)
    
    # Get config path
    config_path = "configs/inference/realtime.yaml"
    
    # Load current config
    with open(config_path, 'r') as f:
        config = yaml.safe_load(f)
    
    if 'avator_1' not in config:
        print("❌ Error: No avatar configuration found in realtime.yaml")
        return
    
    # Get paths from config or user input
    print("\n1. Use paths from realtime.yaml")
    print("2. Enter custom paths")
    choice = input("\nSelect option (1 or 2): ").strip()
    
    if choice == "2":
        video_path = input("Enter video path: ").strip()
        audio_path = input("Enter audio path: ").strip()
    else:
        video_path = config['avator_1'].get('video_path')
        # Get first audio clip
        audio_clips = config['avator_1'].get('audio_clips', {})
        if audio_clips:
            audio_path = list(audio_clips.values())[0]
        else:
            audio_path = input("No audio found in config. Enter audio path: ").strip()
    
    # Validate paths
    if not os.path.exists(video_path):
        print(f"❌ Video file not found: {video_path}")
        return
    
    if not os.path.exists(audio_path):
        print(f"❌ Audio file not found: {audio_path}")
        return
    
    print(f"\n📁 Input Files:")
    print(f"  Video: {video_path}")
    print(f"  Audio: {audio_path}")
    
    try:
        # Duplicate video to match audio duration
        new_video_path = duplicate_video_to_match_audio(video_path, audio_path)
        
        # Update config only if video was extended
        if new_video_path != video_path:
            update_realtime_config(new_video_path, audio_path, config_path)
            
            print("\n" + "="*60)
            print("✅ VIDEO PREPARATION COMPLETE!")
            print("="*60)
            print("\nYou can now run MuseTalk with the command:")
            print("\npython -m scripts.realtime_inference \\")
            print("  --inference_config configs\\inference\\realtime.yaml \\")
            print("  --result_dir results\\realtime \\")
            print("  --unet_model_path models\\musetalkV15\\unet.pth \\")
            print("  --unet_config models\\musetalkV15\\musetalk.json \\")
            print("  --version v15 --fps 25 --ffmpeg_path C:\\ffmpeg\\bin")
        else:
            print("\n✅ Video is already the correct length. No changes needed.")
            
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()

def run_musetalk():
    """Run MuseTalk after video preparation"""
    print("\n" + "="*60)
    print("🚀 RUNNING MUSETALK")
    print("="*60)
    
    cmd = [
        "python", "-m", "scripts.realtime_inference",
        "--inference_config", "configs\\inference\\realtime.yaml",
        "--result_dir", "results\\realtime",
        "--unet_model_path", "models\\musetalkV15\\unet.pth",
        "--unet_config", "models\\musetalkV15\\musetalk.json",
        "--version", "v15",
        "--fps", "25",
        "--ffmpeg_path", "C:\\ffmpeg\\bin"
    ]
    
    print("\nCommand:", " ".join(cmd))
    print("\nRunning MuseTalk...")
    
    result = subprocess.run(cmd)
    
    if result.returncode == 0:
        print("\n✅ MuseTalk completed successfully!")
        print("Check the results in: results\\realtime")
    else:
        print(f"\n❌ MuseTalk failed with return code: {result.returncode}")
    
    return result.returncode

def complete_pipeline():
    """
    Complete pipeline:
    1. Prepare video
    2. Run MuseTalk
    """
    print("\n" + "="*60)
    print("🎭 NINA MUSETALK - COMPLETE PIPELINE")
    print("="*60)
    
    # Step 1: Prepare video
    print("\nSTEP 1: Preparing video...")
    print("-" * 40)
    
    config_path = "configs/inference/realtime.yaml"
    
    # Load config
    with open(config_path, 'r') as f:
        config = yaml.safe_load(f)
    
    if 'avator_1' not in config:
        print("❌ Error: No avatar configuration found")
        return
    
    # Get paths
    video_path = config['avator_1'].get('video_path')
    audio_clips = config['avator_1'].get('audio_clips', {})
    
    if not video_path:
        video_path = input("Enter video path: ").strip()
    
    if not audio_clips:
        audio_path = input("Enter audio path: ").strip()
    else:
        audio_path = list(audio_clips.values())[0]
    
    print(f"\n📁 Processing:")
    print(f"  Video: {video_path}")
    print(f"  Audio: {audio_path}")
    
    # Validate files
    if not os.path.exists(video_path):
        print(f"❌ Video not found: {video_path}")
        return
    
    if not os.path.exists(audio_path):
        print(f"❌ Audio not found: {audio_path}")
        return
    
    try:
        # Prepare video
        new_video_path = duplicate_video_to_match_audio(video_path, audio_path)
        
        # Update config if needed
        if new_video_path != video_path:
            update_realtime_config(new_video_path, audio_path, config_path)
        
        # Step 2: Run MuseTalk
        print("\nSTEP 2: Running MuseTalk...")
        print("-" * 40)
        
        return_code = run_musetalk()
        
        print("\n" + "="*60)
        print("🏁 PIPELINE COMPLETE!")
        print("="*60)
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    print("\n🎭 NINA MUSETALK RUNNER")
    print("="*40)
    print("1. Prepare video only")
    print("2. Run MuseTalk only (assumes video is prepared)")
    print("3. Complete pipeline (prepare + run)")
    print("4. Exit")
    
    choice = input("\nSelect option (1-4): ").strip()
    
    if choice == "1":
        prepare_video_only()
    elif choice == "2":
        run_musetalk()
    elif choice == "3":
        complete_pipeline()
    else:
        print("Exiting...")