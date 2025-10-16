import os
import urllib.request
import time

def download_background_music():
    print("Setting up background music...")
    
    # Create assets directory if it doesn't exist
    os.makedirs("assets", exist_ok=True)
    output_path = os.path.join("assets", "background.mp3")
    
    # If background music already exists, skip download
    if os.path.exists(output_path):
        print("Background music already exists!")
        return True
    
    # List of royalty-free music URLs (in case some fail)
    
    music_urls = [
    "https://safeareamusic.com/wp-content/uploads/2024/04/Balinese-sun.mp3",
    "https://safeareamusic.com/wp-content/uploads/2024/04/Bad-Dirty-Dancing.mp3",
    "https://safeareamusic.com/wp-content/uploads/2024/04/Petal-of-happiness.mp3",
    "https://safeareamusic.com/wp-content/uploads/2024/04/Old-memory.mp3",
    "https://safeareamusic.com/wp-content/uploads/2024/04/Balinese-Witch.mp3",
    "https://safeareamusic.com/wp-content/uploads/2024/04/Heavenly-Space-1.mp3",
    "https://safeareamusic.com/wp-content/uploads/2024/04/DUO.mp3",
    "https://safeareamusic.com/wp-content/uploads/2024/04/Gipno.mp3",
    ]

    # Try each URL until one works
    for url in music_urls:
        try:
            print(f"Downloading background music from {url}...")
            urllib.request.urlretrieve(url, output_path)
            print("Background music downloaded successfully!")
            return True
        except Exception as e:
            print(f"Failed to download from {url}: {e}")
            # If download failed, wait a bit before trying next URL
            time.sleep(2)
            continue
    
    print("Failed to download background music from all sources!")
    return False

if __name__ == "__main__":
    download_background_music() 