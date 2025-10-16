import os
import urllib.request
import zipfile
import shutil
import sys

def setup_ffmpeg():
    print("Setting up FFmpeg...")
    
    # Create ffmpeg directory if it doesn't exist
    if not os.path.exists("C:\\ffmpeg"):
        os.makedirs("C:\\ffmpeg")
    
    # Check if FFmpeg is already installed
    if os.path.exists("C:\\ffmpeg\\bin\\ffmpeg.exe"):
        print("FFmpeg is already installed!")
        return True
    
    try:
        # Download FFmpeg
        print("Downloading FFmpeg...")
        url = "https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/ffmpeg-master-latest-win64-gpl.zip"
        zip_path = "ffmpeg-master-latest-win64-gpl.zip"
        
        if not os.path.exists(zip_path):
            urllib.request.urlretrieve(url, zip_path)
        
        # Extract FFmpeg
        print("Extracting FFmpeg...")
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall("C:\\ffmpeg_temp")
        
        # Move files to correct location
        src_dir = "C:\\ffmpeg_temp\\ffmpeg-master-latest-win64-gpl"
        for item in os.listdir(src_dir):
            s = os.path.join(src_dir, item)
            d = os.path.join("C:\\ffmpeg", item)
            if os.path.exists(d):
                shutil.rmtree(d) if os.path.isdir(d) else os.remove(d)
            shutil.move(s, d)
        
        # Clean up
        shutil.rmtree("C:\\ffmpeg_temp")
        os.remove(zip_path)
        
        # Add to PATH if not already there
        if "C:\\ffmpeg\\bin" not in os.environ['PATH']:
            os.environ['PATH'] += ";C:\\ffmpeg\\bin"
        
        print("FFmpeg setup completed successfully!")
        print("Please restart your terminal/IDE for PATH changes to take effect.")
        return True
        
    except Exception as e:
        print(f"Error setting up FFmpeg: {e}")
        return False

if __name__ == "__main__":
    setup_ffmpeg() 