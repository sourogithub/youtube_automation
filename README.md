# News Video Automation System

This system automatically creates news videos from articles, complete with narration, images, and background music.

## Setup Instructions

1. Install Python requirements:
   ```bash
   pip install -r requirements.txt
   ```

2. Install FFmpeg:
   - Run `setup_ffmpeg.py` to automatically download and set up FFmpeg
   - Or manually download FFmpeg and add it to your PATH

3. Create a virtual environment (recommended):
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

## Usage

### 1. Scraping News
```bash
python news_scraper.py
```
This will:
- Scrape news from multiple sources
- Download relevant images
- Save everything to NEWS_DATA.xlsx

### 2. Generating Videos
```bash
python news_automation_fixed.py
```
This will:
- Read news data from the Excel file
- Generate narration audio
- Create videos with images
- Add background music
- Save final videos in the Final_videos folder

## Features

- Multi-source news scraping
- High-quality text-to-speech narration
- Support for multiple images per video
- Automatic background music
- Professional video formatting
- Error handling and logging

## File Structure

- `news_scraper.py`: News scraping script
- `news_automation_fixed.py`: Video generation script
- `download_music.py`: Background music downloader
- `setup_ffmpeg.py`: FFmpeg setup helper
- `requirements.txt`: Python dependencies
- `assets/`: Background music storage
- `Final_videos/`: Output folder for completed videos

## Requirements

- Python 3.7+
- FFmpeg
- Internet connection for news scraping and image download
- Excel file with news data (created by scraper)

## Troubleshooting

1. If videos have no audio:
   - Check if FFmpeg is properly installed
   - Ensure the Excel file has valid content
   - Check the Result folder for intermediate files

2. If images are missing:
   - Check your internet connection
   - Verify image URLs in the Excel file
   - Look for error messages in news_automation.log

3. If background music is missing:
   - Run `python download_music.py` to download it manually
   - Or place your own background.mp3 in the assets folder

## Notes

- The system supports up to 10 images per video
- Videos include smooth transitions between images
- Background music volume is set to 15% to not overpower narration
- Videos are generated in 720p HD quality 