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
from dotenv import load_dotenv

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
            
        # Clean up URL
        url = url.strip('[]\'\" ')
        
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
'''
def setup_azure_tts():
    """Initialize Azure Text-to-Speech service"""
    load_dotenv()  # Load environment variables from .env file
    
    # Get Azure credentials from environment variables
    speech_key = os.getenv('AZURE_SPEECH_KEY')
    service_region = os.getenv('AZURE_SPEECH_REGION')
    
    if not speech_key or not service_region:
        print("Azure credentials not found. Falling back to pyttsx3...")
        return None
        
    try:
        # Initialize speech config
        speech_config = speechsdk.SpeechConfig(subscription=speech_key, region=service_region)
        # Use a neural voice for more natural sound
        speech_config.speech_synthesis_voice_name = "en-US-JennyNeural"
        return speech_config
    except Exception as e:
        print(f"Error setting up Azure TTS: {e}")
        return None
'''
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
            
        # Configure pyttsx3 for optimal voice quality
        engine.setProperty('volume', 1.0)
        voices = engine.getProperty('voices')
        voice_index = index % len(voices)
        engine.setProperty('voice', voices[voice_index].id)
        engine.setProperty('rate', 165)  # Slightly slower for better pronunciation
        
        # Generate audio
        engine.save_to_file(text, output_file)
        engine.runAndWait()
        
        # Enhanced audio processing with FFmpeg
        os.chdir("C:\\ffmpeg\\bin\\")
        
        # Apply audio enhancements
        ffmpeg_cmd = (
            f'ffmpeg -i "{output_file}" '
            f'-af "volume=1.5,highpass=f=75,lowpass=f=12000,'
            f'equalizer=f=2000:t=h:w=1:g=2,'
            f'equalizer=f=100:t=h:w=1:g=-4,'
            f'acompressor=threshold=0.3:ratio=3:attack=200:release=1000" '
            f'-ar 44100 -ac 2 -b:a 192k "{result_file}"'
        )
        
        print("Enhancing audio quality...")
        result = os.system(ffmpeg_cmd)
        if result != 0:
            print("Audio enhancement failed")
            # If enhancement fails, use original audio
            shutil.copy(output_file, result_file)
            
        print("Audio generated successfully")
        return True
        
    except Exception as e:
        print(f"Error generating audio: {e}")
        return False

def split_image_url(image_url):
    """Split image URLs using a unique delimiter and clean them"""
    if isinstance(image_url, list):
        # If it's already a list, clean each URL
        urls = [url.strip('[]\'\" ') for url in image_url if url and url.strip()]
        return urls[:10] if len(urls) > 10 else urls  # Limit to 10 images max
    elif isinstance(image_url, str):
        # Remove any square brackets and quotes
        image_url = image_url.strip('[]\'\" ')
        
        # First try splitting with ||##|| delimiter
        urls = [url.strip() for url in image_url.split('||##||') if url.strip()]
        
        # If no URLs found or only one URL found, try comma as fallback
        if len(urls) <= 1:
            urls = [url.strip() for url in image_url.split(',') if url.strip()]
        
        # Clean all URLs
        urls = [url.strip('[]\'\" ') for url in urls if url and url.strip()]
        
        return urls[:10] if len(urls) > 10 else urls  # Limit to 10 images max
    return []

def generate_video(index, news_type, content, image_url, types, title):
    try:
        # Setup paths
        audio_path = os.path.join(source_path, 'audio', str(news_type))
        video_path = os.path.join(source_path, 'video', str(news_type))
        result_path = os.path.join(source_path, 'Result')
        final_path = os.path.join(source_path, 'Final_videos')
        temp_path = os.path.join(source_path, 'temp')
        os.makedirs(temp_path, exist_ok=True)
        
        audio_file = os.path.join(result_path, f"{index}.mp3")
        video_file = os.path.join(video_path, f"{index}.mp4")
        
        # Create clean title for final video
        clean_title = clean_sentence(title)
        final_video = os.path.join(final_path, f"{clean_title}.mp4")
        
        print(f"\nGenerating video {index}")
        print(f"Audio: {audio_file}")
        print(f"Output: {final_video}")
        
        # Check audio file exists and duration
        if not os.path.exists(audio_file):
            print("Audio file not found")
            return False
            
        # Check audio duration (1-10 minutes)
        audio_length = audio_duration(audio_file)
        if audio_length < 60 or audio_length > 600:
            print(f"Audio duration ({audio_length:.2f} seconds) outside allowed range (60-600 seconds)")
            return False
            
        # Get multiple images
        image_urls = split_image_url(image_url)
        if not image_urls:
            print("No valid image URLs")
            return False
            
        print(f"Processing {len(image_urls)} images...")
        
        # Download and verify all images
        image_files = []
        for i, url in enumerate(image_urls[:10]):  # Process up to 10 images
            image_file = os.path.join(result_path, f"{index}_{i}.jpg")
            if download_image(url, image_file):
                try:
                    img = Image.open(image_file)
                    # Verify image is valid
                    img.verify()
                    # Reopen after verify
                    img = Image.open(image_file)
                    # Use 720p with fastest resampling
                    img = img.resize((1280, 720), Image.Resampling.NEAREST)
                    img.save(image_file, quality=70, optimize=True, progressive=False)
                    image_files.append(image_file)
                    print(f"Image {i+1} processed successfully")
                except Exception as e:
                    print(f"Invalid image {i+1}: {e}")
                    if os.path.exists(image_file):
                        os.remove(image_file)
            else:
                print(f"Failed to download image {i+1}")
        
        if not image_files:
            print("No valid images available")
            return False
            
        # Create directories
        os.makedirs(video_path, exist_ok=True)
        os.makedirs(final_path, exist_ok=True)
        
        # Calculate durations - ensure minimum 3 seconds per image
        image_duration = max(3, audio_length / len(image_files))
        
        # Generate video with FFmpeg
        os.chdir("C:\\ffmpeg\\bin\\")
        
        # Create concat file with transition effects
        concat_file = os.path.join(temp_path, f"{index}_concat.txt")
        with open(concat_file, 'w') as f:
            for i, img in enumerate(image_files):
                f.write(f"file '{img}'\n")
                f.write(f"duration {image_duration}\n")
            # Write the last image again (required by concat demuxer)
            f.write(f"file '{image_files[-1]}'\n")
        
        print(f"Using {len(image_files)} images with {image_duration:.2f} seconds per image")
        
        # Create video with transitions
        temp_video = os.path.join(temp_path, f"{index}_temp.mp4")
        
        # Ultra-fast video generation with progress
        cmd1 = (
            f'ffmpeg -y -f concat -safe 0 -i "{concat_file}" '
            f'-c:v libx264 -preset ultrafast -tune fastdecode -crf 35 '
            f'-pix_fmt yuv420p -r 24 -g 24 -bf 0 -refs 1 -threads 8 '
            f'-x264opts no-cabac:aq-mode=0:no-deblock:keyint=24 '
            f'-flags +low_delay -movflags +faststart '
            f'-maxrate 2000k -bufsize 4000k '
            f'-progress pipe:1 "{temp_video}" 2>&1'
        )
        
        print("Generating video...")
        success = os.system(cmd1) == 0
        
        if not success:
            print("Video generation failed")
            return False
        
        # Get background music
        bg_music = os.path.join(source_path, 'assets', 'background.mp3')
        
        # Try to download background music if it doesn't exist
        if not os.path.exists(bg_music):
            try:
                from download_music import download_background_music
                download_background_music()
            except Exception as e:
                print(f"Failed to download background music: {e}")
        
        # Ultra-fast audio addition with progress
        if os.path.exists(bg_music):
            print("Adding background music...")
            cmd2 = (
                f'ffmpeg -y -i "{temp_video}" -i "{audio_file}" -i "{bg_music}" '
                f'-filter_complex "[1:a]volume=1.0[a1];[2:a]volume=0.15,aloop=loop=-1:size=2e+09[a2];'
                f'[a1][a2]amix=inputs=2:duration=first[aout]" '
                f'-map 0:v -map "[aout]" -c:v copy -c:a aac -b:a 192k '
                f'-ac 2 -ar 44100 -shortest -max_muxing_queue_size 1024 '
                f'-progress pipe:1 "{final_video}" 2>&1'
            )
        else:
            print("No background music found, using narration audio only...")
            cmd2 = (
                f'ffmpeg -y -i "{temp_video}" -i "{audio_file}" '
                f'-c:v copy -c:a aac -b:a 192k -ac 2 -ar 44100 '
                f'-shortest -max_muxing_queue_size 1024 '
                f'-progress pipe:1 "{final_video}" 2>&1'
            )
        
        print("Adding audio to video...")
        result = os.system(cmd2)
        if result != 0:
            print("Audio addition failed")
            return False
            
        # Clean up temporary files
        if os.path.exists(temp_video):
            os.remove(temp_video)
        if os.path.exists(concat_file):
            os.remove(concat_file)
        for img in image_files:
            if os.path.exists(img):
                os.remove(img)
            
        print(f"Video generated successfully: {final_video}")
        return True
    except Exception as e:
        print(f"Error generating video: {e}")
        return False

def resize_image(img, target_size):
    """Resize image to target size while maintaining aspect ratio"""
    original_width, original_height = img.size
    target_width, target_height = target_size
    
    # Calculate aspect ratios
    original_aspect = original_width / original_height
    target_aspect = target_width / target_height
    
    # Determine new size
    if original_aspect > target_aspect:
        # Image is wider than target
        new_width = target_width
        new_height = int(target_width / original_aspect)
    else:
        # Image is taller than target
        new_height = target_height
        new_width = int(target_height * original_aspect)
    
    # Resize image
    resized_img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
    
    # Create new image with padding
    new_img = Image.new('RGB', target_size, (0, 0, 0))
    paste_x = (target_width - new_width) // 2
    paste_y = (target_height - new_height) // 2
    new_img.paste(resized_img, (paste_x, paste_y))
    
    return new_img

def preprocess_excel(dataframe, news, images, types):
    try:
        print("\nPreprocessing Excel file...")
        print(f"Found {len(dataframe)} rows")
        
        for index, row in dataframe.iterrows():
            try:
                # Get data from correct columns
                title = str(row['Title']).strip()
                content = str(row['Content']).strip()
                
                # Handle multiple image URLs with unique delimiter
                image_urls = str(row['ImageURL']).strip()
                
                # First try splitting with ||##|| delimiter
                urls = [url.strip() for url in image_urls.split('||##||') if url.strip()]
                
                # If no URLs found or only one URL found, try comma as fallback
                if len(urls) <= 1:
                    urls = [url.strip() for url in image_urls.split(',') if url.strip()]
                
                # Clean and validate URLs
                urls = [url.strip('[]\'\" ') for url in urls if url and url.strip()]
                
                if not urls:
                    print(f"Skipping row {index + 1}: No valid image URLs")
                    continue
                    
                news_type = str(row['Type']).strip()
                
                if not all([title, content, news_type]):
                    print(f"Skipping row {index + 1}: Missing required data")
                    continue
                
                # Combine title and content
                full_text = f"{title}\n\n{content}"
                
                news.append(full_text)
                images.append(urls)  # Store as list of URLs
                types.append(news_type)
                m_heading.append(title)
                
                print(f"Processed row {index + 1}:")
                print(f"Title: {title[:100]}...")
                print(f"Content length: {len(content)} characters")
                print(f"Number of images: {len(urls)}")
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
        # Force immediate output
        import sys
        sys.stdout.reconfigure(line_buffering=True)
        
        print("\n=== Starting News Video Automation ===\n")
        print("Current working directory:", os.getcwd())
        
        # Initialize text-to-speech
        global engine
        engine = pyttsx3.init()
        print("Text-to-speech initialized")
        sys.stdout.flush()
        
        # Clean workspace
        clean_workspace()
        
        # Initialize lists
        news = []
        images = []
        types = []
        global m_heading
        m_heading = []
        
        # Process Excel file
        excel_path = os.path.join(source_path, 'NEWS_DATA.xlsx')
        print(f"\nLooking for Excel file at: {excel_path}")
        
        if not os.path.exists(excel_path):
            print(f"Excel file not found: {excel_path}")
            # Try with NEWS_DATA.xlsx
            excel_path = os.path.join(source_path, 'NEWS_DATA.xlsx')
            print(f"Trying alternate path: {excel_path}")
            if not os.path.exists(excel_path):
                print("No Excel file found")
                return
        
        print("\nReading Excel file...")
        try:
            df = pd.read_excel(excel_path)
            print("\nExcel file content:")
            print(df.head())
            print(f"\nTotal rows: {len(df)}")
        except Exception as e:
            print(f"Error reading Excel: {e}")
            return
            
        print("\nPreprocessing Excel data...")
        preprocess_excel(df, news, images, types)
        
        if not news:
            print("No news items to process")
            return
            
        print(f"\nFound {len(news)} articles to process")
        
        # Create directories
        print("\nCreating directories...")
        create_directories(types)
        
        # Process each news item
        total_items = len(news)
        for i in range(total_items):
            print(f"\n{'='*50}")
            print(f"Processing item {i + 1}/{total_items}")
            print(f"Title: {m_heading[i][:100]}")
            print(f"Type: {types[i]}")
            print(f"{'='*50}\n")
            
            # Generate text file
            if not generate_file(i, types[i], news[i], images[i], types):
                print(f"Failed to generate text file for item {i + 1}")
                continue
            
            # Generate audio
            if not generate_audio(i, types[i], news[i], images[i], types):
                print(f"Failed to generate audio for item {i + 1}")
                continue
            
            # Generate video
            if not generate_video(i, types[i], news[i], images[i], types, m_heading[i]):
                print(f"Failed to generate video for item {i + 1}")
                continue
            
            print(f"\nCompleted item {i + 1}/{total_items}")
        
        print("\n=== News Video Automation Complete ===")
        
    except Exception as e:
        print(f"Fatal error in main: {e}")
        import traceback
        traceback.print_exc()
        logging.error(f"Fatal error: {e}")
        sys.exit(1)

# Set source path
source_path = os.path.abspath(os.path.dirname(__file__))
print(f"Working directory: {source_path}")

if __name__ == "__main__":
    main()