import pandas as pd
import requests
from datetime import datetime, timedelta
import time
from bs4 import BeautifulSoup
import random
import re
import html
import feedparser
import concurrent.futures
import urllib3
import os

# Disable SSL warnings
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

class NewsScraperWeb:
    def __init__(self):
        self.news_data = []
        self.current_id = 1
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        # Define all news sources and their feeds
        self.news_sources = {
            'Reuters': {
                'Top': 'https://www.reutersagency.com/feed/?taxonomy=best-topics&post_type=best',
                'World': 'https://www.reutersagency.com/feed/?best-topics=world&post_type=best',
                'Business': 'https://www.reutersagency.com/feed/?best-topics=business&post_type=best',
                'Technology': 'https://www.reutersagency.com/feed/?best-topics=tech&post_type=best',
                'Sports': 'https://www.reutersagency.com/feed/?best-topics=sports&post_type=best'
            },
            'Associated Press': {
                'Top': 'https://feeds.feedburner.com/AP-TopNews',
                'World': 'https://feeds.feedburner.com/AP-WorldNews',
                'Business': 'https://feeds.feedburner.com/AP-Business',
                'Technology': 'https://feeds.feedburner.com/AP-Technology',
                'Sports': 'https://feeds.feedburner.com/AP-Sports',
                'Entertainment': 'https://feeds.feedburner.com/AP-Entertainment'
            },
            'CNN': {
                'World': 'http://rss.cnn.com/rss/edition_world.rss',
                'Business': 'http://rss.cnn.com/rss/money_news_international.rss',
                'Technology': 'http://rss.cnn.com/rss/edition_technology.rss',
                'Sports': 'http://rss.cnn.com/rss/edition_sport.rss',
                'Entertainment': 'http://rss.cnn.com/rss/edition_entertainment.rss',
                'Health': 'http://rss.cnn.com/rss/cnn_health.rss',
                'Travel': 'http://rss.cnn.com/rss/edition_travel.rss'
            },
            'BBC': {
                'World': 'http://feeds.bbci.co.uk/news/world/rss.xml',
                'Business': 'http://feeds.bbci.co.uk/news/business/rss.xml',
                'Technology': 'http://feeds.bbci.co.uk/news/technology/rss.xml',
                'Entertainment': 'http://feeds.bbci.co.uk/news/entertainment_and_arts/rss.xml',
                'Science': 'http://feeds.bbci.co.uk/news/science_and_environment/rss.xml',
                'Health': 'http://feeds.bbci.co.uk/news/health/rss.xml'
            },
            'NPR': {
                'News': 'https://feeds.npr.org/1001/rss.xml',
                'World': 'https://feeds.npr.org/1004/rss.xml',
                'Business': 'https://feeds.npr.org/1006/rss.xml',
                'Technology': 'https://feeds.npr.org/1019/rss.xml',
                'Science': 'https://feeds.npr.org/1007/rss.xml',
                'Health': 'https://feeds.npr.org/1001/rss.xml'
            },
            'The Guardian': {
                'World': 'https://www.theguardian.com/world/rss',
                'Business': 'https://www.theguardian.com/business/rss',
                'Technology': 'https://www.theguardian.com/technology/rss',
                'Sports': 'https://www.theguardian.com/sport/rss',
                'Science': 'https://www.theguardian.com/science/rss',
                'Entertainment': 'https://www.theguardian.com/culture/rss'
            }
        }

    def get_formatted_date(self):
        return datetime.now().strftime('%Y-%m-%d')

    def clean_text(self, text):
        if not text:
            return ""
        # Unescape HTML entities
        text = html.unescape(text)
        # Remove HTML tags
        text = re.sub(r'<[^>]+>', '', text)
        # Remove extra whitespace and newlines
        text = re.sub(r'\s+', ' ', text.strip())
        return text

    def fetch_full_article(self, url, source_name):
        """Fetch and extract the full content of an article"""
        try:
            response = requests.get(url, headers=self.headers, verify=False, timeout=10)
            response.raise_for_status()
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Remove unwanted elements
            for elem in soup.find_all(['script', 'style', 'nav', 'header', 'footer', 'iframe']):
                elem.decompose()
            
            article_text = ""
            
            # Different sources have different article structures
            if source_name == 'Reuters':
                article_body = soup.find('div', class_='article-body')
                if article_body:
                    paragraphs = article_body.find_all('p')
                    article_text = ' '.join(p.get_text().strip() for p in paragraphs)
            
            elif source_name == 'Associated Press':
                article_body = soup.find('div', class_='Article')
                if article_body:
                    paragraphs = article_body.find_all('p')
                    article_text = ' '.join(p.get_text().strip() for p in paragraphs)
            
            elif source_name == 'CNN':
                article_body = soup.find('div', class_='article__content')
                if article_body:
                    paragraphs = article_body.find_all('p')
                    article_text = ' '.join(p.get_text().strip() for p in paragraphs)
            
            elif source_name == 'BBC':
                article_body = soup.find('article')
                if article_body:
                    paragraphs = article_body.find_all('p')
                    article_text = ' '.join(p.get_text().strip() for p in paragraphs)
            
            elif source_name == 'NPR':
                article_body = soup.find('div', id='storytext')
                if article_body:
                    paragraphs = article_body.find_all('p')
                    article_text = ' '.join(p.get_text().strip() for p in paragraphs)
            
            elif source_name == 'The Guardian':
                article_body = soup.find('div', class_='article-body-commercial-selector')
                if article_body:
                    paragraphs = article_body.find_all('p')
                    article_text = ' '.join(p.get_text().strip() for p in paragraphs)
            
            # If no specific parser worked, try common article containers
            if not article_text:
                # Try common article content containers
                content_containers = [
                    'article',
                    'main',
                    {'class_': ['article-body', 'story-body', 'content-body', 'story-content']},
                    {'itemprop': 'articleBody'}
                ]
                
                for container in content_containers:
                    if isinstance(container, dict):
                        article_body = soup.find('div', **container)
                    else:
                        article_body = soup.find(container)
                    
                    if article_body:
                        paragraphs = article_body.find_all('p')
                        article_text = ' '.join(p.get_text().strip() for p in paragraphs)
                        break
            
            # Clean the extracted text
            article_text = self.clean_text(article_text)
            
            # Ensure minimum content length (roughly 10 sentences)
            if len(article_text.split('.')) < 10:
                return None
                
            return article_text
            
        except Exception as e:
            print(f"Error fetching article content from {url}: {str(e)}")
            return None

    def clean_old_excel_files(self):
        """Remove existing Excel files before starting new scrape"""
        excel_files = ['NEWS_DATA.xlsx', 'NEWS_DATA_NEW.xlsx']
        for file in excel_files:
            if os.path.exists(file):
                try:
                    os.remove(file)
                    print(f"Removed existing file: {file}")
                except Exception as e:
                    print(f"Error removing {file}: {e}")

    def check_content_length(self, content):
        """
        Check if content meets length requirements
        Returns:
        - True if content has 10 or more sentences
        - False if content has less than 10 sentences
        """
        if not content:
            return False
            
        # Split content into sentences (considering multiple punctuation marks)
        sentences = re.split(r'[.!?]+', content)
        # Remove empty sentences and whitespace
        sentences = [s.strip() for s in sentences if s.strip()]
        sentence_count = len(sentences)
        
        # Must have at least 10 sentences
        if sentence_count >= 10:
            return True
            
        # Skip if less than 10 sentences
        print(f"Content too short: {sentence_count} sentences (need minimum 10)")
        return False

    def process_feed(self, source_name, category, feed_url):
        """Process a single RSS feed"""
        try:
            print(f"Fetching {category} news from {source_name}...")
            feed = feedparser.parse(feed_url)
            
            articles = []
            for entry in feed.entries[:30]:  # Get up to 30 articles from each feed
                try:
                    # Get article URL and basic info
                    article_url = entry.link
                    title = self.clean_text(entry.title)
                    
                    # Try to get full article content
                    content = self.fetch_full_article(article_url, source_name)
                    
                    # If full content fetch failed, use summary as fallback
                    if not content:
                        if hasattr(entry, 'description'):
                            content = self.clean_text(entry.description)
                        elif hasattr(entry, 'summary'):
                            content = self.clean_text(entry.summary)
                    
                    # Skip if content doesn't meet length requirements
                    if not self.check_content_length(content):
                        continue
                    
                    # Get author if available
                    author = entry.get('author', f'{source_name} Staff')
                    
                    # Get images from multiple sources
                    images = []
                    if hasattr(entry, 'media_content'):
                        media = entry.get('media_content', [])
                        for m in media:
                            img_url = m.get('url', '')
                            if img_url and img_url not in images:
                                images.append(img_url)
                    if hasattr(entry, 'links'):
                        for link in entry.links:
                            if link.get('type', '').startswith('image/'):
                                img_url = link.get('href', '')
                                if img_url and img_url not in images:
                                    images.append(img_url)
                    
                    # Limit to 10 images
                    images = images[:10]
                    
                    articles.append({
                        'Title': title,
                        'Content': content,
                        'URL': article_url,
                        'Author': author,
                        'ImageURL': '||##||'.join(images) if images else '',  # Store multiple image URLs with unique delimiter
                        'Type': category,
                        'Source': source_name
                    })
                    print(f"Found article: {title} ({len(content.split('.'))} sentences)")
                    
                except Exception as e:
                    print(f"Error processing article: {str(e)}")
                    continue
                
            return articles
            
        except Exception as e:
            print(f"Error fetching {category} from {source_name}: {str(e)}")
            return []

    def fetch_news(self):
        """Fetch news from multiple sources using parallel processing"""
        print("Starting news collection from multiple sources...")
        
        # First clean up old Excel files
        self.clean_old_excel_files()
        
        all_feeds = []
        for source_name, categories in self.news_sources.items():
            for category, feed_url in categories.items():
                all_feeds.append((source_name, category, feed_url))
        
        # Process feeds in parallel
        articles = []
        with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
            future_to_feed = {
                executor.submit(self.process_feed, source, category, url): (source, category)
                for source, category, url in all_feeds
            }
            
            for future in concurrent.futures.as_completed(future_to_feed):
                source, category = future_to_feed[future]
                try:
                    articles.extend(future.result())
                except Exception as e:
                    print(f"Error processing {category} from {source}: {str(e)}")
        
        # Add IDs and dates to articles
        for idx, article in enumerate(articles):
            article['ID'] = f"{idx + 1}-1"
            article['Date'] = self.get_formatted_date()
            self.news_data.append(article)
        
        print(f"\nCollected {len(self.news_data)} articles with 10+ sentences")

    def save_to_excel(self):
        """Save the collected news data to an Excel file"""
        if not self.news_data:
            print("No news data to save!")
            return
            
        df = pd.DataFrame(self.news_data)
        print(f"\nSaving {len(df)} news articles")
        
        # Try different filenames if the original is locked
        output_file = 'NEWS_DATA.xlsx'
        backup_file = 'NEWS_DATA_NEW.xlsx'
        
        try:
            # Try saving to the original file
            df.to_excel(output_file, index=False)
            print(f"News data saved to {output_file}")
        except PermissionError:
            try:
                # Try saving to a backup file
                print(f"Could not save to {output_file}, trying {backup_file}...")
                df.to_excel(backup_file, index=False)
                print(f"News data saved to {backup_file}")
            except Exception as e:
                print(f"Error saving data: {str(e)}")
                # Last resort: save to a timestamped file
                timestamp_file = f'NEWS_DATA_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx'
                try:
                    df.to_excel(timestamp_file, index=False)
                    print(f"News data saved to {timestamp_file}")
                except Exception as e:
                    print(f"Failed to save data to any file: {str(e)}")
        except Exception as e:
            print(f"Error saving data: {str(e)}")

def main():
    scraper = NewsScraperWeb()
    
    print("Starting news collection...")
    scraper.fetch_news()
    
    print("Saving data to Excel...")
    scraper.save_to_excel()
    
    print("News scraping completed!")

if __name__ == "__main__":
    main() 