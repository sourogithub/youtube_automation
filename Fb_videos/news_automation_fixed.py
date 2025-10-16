import os
import re
import shutil
import time
import pandas as pd
import datetime
import urllib.request
from PIL import Image
from pydub.utils import mediainfo
import pyttsx3
import logging
import sys

def setup_logging():
    # Force immediate output
    sys.stdout.reconfigure(line_buffering=True)
    
    # Clear previous log file if it exists
    if os.path.exists('news_automation.log'):
        os.remove('news_automation.log')
    
    # Configure logging to both file and console
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(sys.stdout),
            logging.FileHandler('news_automation.log', mode='w', encoding='utf-8')
        ]
    )

def clean_workspace():
    """Clean up workspace before starting"""
    paths_to_clean = ['Final_videos', 'Result', 'text', 'audio', 'video', 'image']
    for path in paths_to_clean:
        full_path = os.path.join(source_path, path)
        if os.path.exists(full_path):
            print(f"Cleaning {path}...")
            shutil.rmtree(full_path)
            print(f"Cleaned {path}")
    print("Workspace cleaned")

def clean_sentence(sentence):
    # Replace spaces with underscores
    sentence = sentence.replace(" ", "_")
    # Remove any non-alphanumeric characters except underscores
    sentence = re.sub(r'[^a-zA-Z0-9_]', '', sentence)
    # Limit the length to avoid too long file names
    sentence = sentence[:100] if len(sentence) > 100 else sentence
    # Ensure the sentence is not empty
    return sentence if sentence else "news_video"

def process_content(contents):
    # Clean the content while preserving important punctuation
    processed_content = re.sub(r'[^\w\s,.!?]', '', str(contents))
    processed_content = re.sub(r'\s+', ' ', processed_content).strip()
    return processed_content

def download_image(url, image_name):
    try:
        if not url or url == 'nan':
            print(f"No valid URL provided for {image_name}")
            return False
            
        chrome_user_agent = (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0.0.0 Safari/537.36"
        )
        
        # Create directory if it doesn't exist
        os.makedirs(os.path.dirname(image_name), exist_ok=True)
        
        print(f"Downloading image from: {url}")
        req = urllib.request.Request(url, headers={'User-Agent': chrome_user_agent})
        with urllib.request.urlopen(req, timeout=10) as response:
            data = response.read()
            if not data:
                print(f"No data received for URL: {url}")
                return False
                
            with open(image_name, 'wb') as f:
                f.write(data)

        print(f"Image downloaded successfully: {image_name}")
        return True

    except Exception as e:
        print(f"Error downloading image: {e}")
        return False

def audio_duration(audio_file):
    try:
        info = mediainfo(audio_file)
        duration = float(info['duration'])
        return duration
    except Exception as e:
        print(f"Error getting audio duration: {e}")
        return 0

def process_time(tm):
    seconds = int(float(tm))
    td = datetime.timedelta(seconds=seconds)
    hours = td.seconds // 3600
    minutes = (td.seconds % 3600) // 60
    seconds = td.seconds % 60
    return '{:02}:{:02}:{:02}'.format(hours, minutes, seconds)

def create_directories(types):
    """Create all necessary directories"""
    base_dirs = ['text', 'audio', 'video', 'image', 'Result', 'Final_videos']
    
    for base_dir in base_dirs:
        path = os.path.join(source_path, base_dir)
        os.makedirs(path, exist_ok=True)
        print(f"Created directory: {path}")
        
        # Create type subdirectories except for Result and Final_videos
        if base_dir not in ['Result', 'Final_videos']:
            for type_name in types:
                type_path = os.path.join(path, str(type_name))
                os.makedirs(type_path, exist_ok=True)
                print(f"Created subdirectory: {type_path}")

def generate_file(index, news_type, content, image_url, types):
    try:
        text_path = os.path.join(source_path, 'text', str(news_type))
        filename = f"{index}.txt"
        file_path = os.path.join(text_path, filename)
        
        print(f"\nGenerating text file {index}")
        print(f"Type: {news_type}")
        print(f"File: {file_path}")
        
        # Process and write content
        processed_content = process_content(content)
        os.makedirs(text_path, exist_ok=True)
        
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(processed_content)
            
        print(f"Text file generated successfully: {file_path}")
        return True
    except Exception as e:
        print(f"Error generating text file: {e}")
        return False

def generate_audio(index, news_type, content, image_url, types):
    try:
        text_path = os.path.join(source_path, 'text', str(news_type))
        audio_path = os.path.join(source_path, 'audio', str(news_type))
        result_path = os.path.join(source_path, 'Result')
        
        input_file = os.path.join(text_path, f"{index}.txt")
        output_file = os.path.join(audio_path, f"{index}.mp3")
        result_file = os.path.join(result_path, f"{index}.mp3")
        
        print(f"\nGenerating audio for file {index}")
        print(f"Input: {input_file}")
        print(f"Output: {output_file}")
        
        # Create directories
        os.makedirs(audio_path, exist_ok=True)
        os.makedirs(result_path, exist_ok=True)
        
        # Read text content
        with open(input_file, 'r', encoding='utf-8') as f:
            text = f.read()
        
        if not text:
            print("No text content to process")
            return False
            
        # Generate audio
        engine.setProperty('volume', 0.8)
        voices = engine.getProperty('voices')
        engine.setProperty('voice', voices[0].id)
        
        engine.save_to_file(text, output_file)
        engine.runAndWait()
        
        # Convert audio using FFmpeg
        os.chdir("C:\\ffmpeg\\bin\\")
        ffmpeg_cmd = f'ffmpeg -i "{output_file}" -c:a libmp3lame -q:a 2 "{result_file}"'
        print(f"Running FFmpeg: {ffmpeg_cmd}")
        
        result = os.system(ffmpeg_cmd)
        if result != 0:
            print(f"FFmpeg error: {result}")
            return False
            
        print("Audio generated successfully")
        return True
    except Exception as e:
        print(f"Error generating audio: {e}")
        return False

def generate_video(index, news_type, content, image_url, types, title):
    try:
        # Setup paths
        audio_path = os.path.join(source_path, 'audio', str(news_type))
        video_path = os.path.join(source_path, 'video', str(news_type))
        result_path = os.path.join(source_path, 'Result')
        final_path = os.path.join(source_path, 'Final_videos')
        
        audio_file = os.path.join(audio_path, f"{index}.mp3")
        image_file = os.path.join(result_path, f"{index}.jpg")
        video_file = os.path.join(video_path, f"{index}.mp4")
        
        # Create clean title for final video
        clean_title = clean_sentence(title)
        final_video = os.path.join(final_path, f"{clean_title}.mp4")
        
        print(f"\nGenerating video {index}")
        print(f"Audio: {audio_file}")
        print(f"Output: {final_video}")
        
        if not os.path.exists(audio_file):
            print("Audio file not found")
            return False
            
        # Download and verify image
        if not download_image(image_url, image_file):
            print("Failed to download image")
            return False
            
        try:
            img = Image.open(image_file)
            print("Image verified successfully")
        except Exception as e:
            print(f"Invalid image: {e}")
            return False
            
        # Get audio duration
        audio_length = audio_duration(audio_file)
        if audio_length <= 0:
            print("Invalid audio duration")
            return False
            
        # Create directories
        os.makedirs(video_path, exist_ok=True)
        os.makedirs(final_path, exist_ok=True)
        
        # Generate video with FFmpeg
        os.chdir("C:\\ffmpeg\\bin\\")
        
        # First FFmpeg command - Create video from image
        cmd1 = f'ffmpeg -loop 1 -i "{image_file}" -c:v libx264 -t {audio_length} -pix_fmt yuv420p -vf scale=1280:720 "{video_file}"'
        print("Running first FFmpeg command...")
        result = os.system(cmd1)
        if result != 0:
            print(f"First FFmpeg command failed: {result}")
            return False
            
        # Second FFmpeg command - Combine video and audio
        cmd2 = f'ffmpeg -i "{video_file}" -i "{audio_file}" -c:v libx264 -c:a aac "{final_video}"'
        print("Running second FFmpeg command...")
        result = os.system(cmd2)
        if result != 0:
            print(f"Second FFmpeg command failed: {result}")
            return False
            
        print(f"Video generated successfully: {final_video}")
        return True
    except Exception as e:
        print(f"Error generating video: {e}")
        return False

def preprocess_excel(dataframe, news, images, types):
    try:
        print("\nPreprocessing Excel file...")
        print(f"Found {len(dataframe)} rows")
        
        for index, row in dataframe.iterrows():
            try:
                # Get data from correct columns
                title = str(row['Title']).strip()
                content = str(row['Content']).strip()
                image_url = str(row['ImageURL']).strip()
                news_type = str(row['Type']).strip()
                
                if not all([title, content, image_url, news_type]):
                    print(f"Skipping row {index + 1}: Missing required data")
                    continue
                
                # Combine title and content
                full_text = f"{title}\n\n{content}"
                
                news.append(full_text)
                images.append(image_url)
                types.append(news_type)
                m_heading.append(title)
                
                print(f"Processed row {index + 1}:")
                print(f"Title: {title[:100]}...")
                print(f"Content length: {len(content)} characters")
                print("-" * 50)
                
            except Exception as e:
                print(f"Error processing row {index + 1}: {e}")
                continue
        
        print(f"\nSuccessfully processed {len(news)} articles")
        
    except Exception as e:
        print(f"Error in preprocess_excel: {e}")
        raise

def main():
    try:
        print("\n=== Starting News Video Automation ===\n")
        
        # Initialize text-to-speech
        global engine
        engine = pyttsx3.init()
        print("Text-to-speech initialized")
        
        # Clean workspace
        clean_workspace()
        
        # Initialize lists
        news = []
        images = []
        types = []
        global m_heading
        m_heading = []
        
        # Process Excel file
        excel_path = os.path.join(source_path, 'NEWS_DATA_NEW.xlsx')
        if not os.path.exists(excel_path):
            print(f"Excel file not found: {excel_path}")
            return
            
        df = pd.read_excel(excel_path)
        preprocess_excel(df, news, images, types)
        
        if not news:
            print("No news items to process")
            return
            
        # Create directories
        create_directories(types)
        
        # Process each news item
        total_items = len(news)
        for i in range(total_items):
            print(f"\nProcessing item {i + 1}/{total_items}")
            print("=" * 50)
            
            # Generate text file
            generate_file(i, types[i], news[i], images[i], types)
            
            # Generate audio
            generate_audio(i, types[i], news[i], images[i], types)
            
            # Generate video
            generate_video(i, types[i], news[i], images[i], types, m_heading[i])
            
        print("\n=== News Video Automation Complete ===")
        
    except Exception as e:
        print(f"Fatal error: {e}")
        logging.error(f"Fatal error: {e}")
        sys.exit(1)

# Set source path
source_path = os.path.abspath(os.path.dirname(__file__))
print(f"Working directory: {source_path}")

if __name__ == "__main__":
    main()