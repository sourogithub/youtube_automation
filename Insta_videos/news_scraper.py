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

    def search_images_from_web(self, query, num_images=5):
        """Search for images using Bing Images"""
        images = []
        try:
            # Clean and encode the search query
            query = query.replace(' ', '+')
            url = f"https://www.bing.com/images/search?q={query}&qft=+filterui:photo-photo&form=IRFLTR"
            
            response = requests.get(url, headers=self.headers, verify=False, timeout=10)
            response.raise_for_status()
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Find image elements
            for img in soup.find_all('img', class_='mimg'):
                src = img.get('src', '')
                if src and src.startswith('http'):
                    images.append(src)
                if len(images) >= num_images:
                    break
                    
        except Exception as e:
            print(f"Error searching images: {e}")
            
        return images

    def get_article_images(self, url, source_name, title, category):
        """Get multiple images from the article and related sources"""
        images = []
        try:
            # 1. Get images from the article page
            response = requests.get(url, headers=self.headers, verify=False, timeout=10)
            response.raise_for_status()
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Find all image elements in the article
            article_images = []
            
            # Look for images in article body
            article_body = None
            if source_name == 'Reuters':
                article_body = soup.find('div', class_='article-body')
            elif source_name == 'Associated Press':
                article_body = soup.find('div', class_='Article')
            elif source_name == 'CNN':
                article_body = soup.find('div', class_='article__content')
            elif source_name == 'BBC':
                article_body = soup.find('article')
            elif source_name == 'NPR':
                article_body = soup.find('div', id='storytext')
            elif source_name == 'The Guardian':
                article_body = soup.find('div', class_='article-body-commercial-selector')
            
            if article_body:
                # Find all img tags
                for img in article_body.find_all('img'):
                    src = img.get('src', '')
                    if src and src.startswith('http') and src not in images:
                        images.append(src)
                
                # Find all picture elements
                for picture in article_body.find_all('picture'):
                    source = picture.find('source')
                    if source:
                        srcset = source.get('srcset', '')
                        if srcset:
                            # Get the highest resolution image from srcset
                            urls = [url.strip().split(' ')[0] for url in srcset.split(',')]
                            if urls and urls[0].startswith('http') and urls[0] not in images:
                                images.append(urls[0])
            
            # 2. Get images from meta tags
            meta_images = soup.find_all('meta', property=['og:image', 'twitter:image'])
            for meta in meta_images:
                content = meta.get('content', '')
                if content and content.startswith('http') and content not in images:
                    images.append(content)
            
            # 3. Search for related images using keywords from title
            keywords = re.findall(r'\w+', title.lower())
            keywords = [k for k in keywords if len(k) > 3]  # Filter out short words
            
            if keywords:
                # Search with title keywords
                title_images = self.search_images_from_web(' '.join(keywords[:3]))
                for img in title_images:
                    if img not in images:
                        images.append(img)
                
                # Search with category
                category_images = self.search_images_from_web(f"{category} {keywords[0]}")
                for img in category_images:
                    if img not in images:
                        images.append(img)
            
            # 4. Add default stock images if needed
            if len(images) < 9:
                stock_images = {
                    'Technology': [
                        'https://images.unsplash.com/photo-1516849841032-87cbac4d88f7',
                        'https://images.unsplash.com/photo-1541185933-ef5d8ed016c2',
                        'https://images.unsplash.com/photo-1451187863213-d1bcbaae3fa3',
                        'https://images.unsplash.com/photo-1518770660439-4636190af475',
                        'https://images.unsplash.com/photo-1526374965328-7f61d4dc18c5'
                    ],
                    'Business': [
                        'https://images.unsplash.com/photo-1486406146926-c627a92ad1ab',
                        'https://images.unsplash.com/photo-1507679799987-c73779587ccf',
                        'https://images.unsplash.com/photo-1454165804606-c3d57bc86b40',
                        'https://images.unsplash.com/photo-1460925895917-afdab827c52f',
                        'https://images.unsplash.com/photo-1523287562758-66c7fc58967f'
                    ],
                    'Science': [
                        'https://images.unsplash.com/photo-1532094349884-543bc11b234d',
                        'https://images.unsplash.com/photo-1517976547714-720226b864c1',
                        'https://images.unsplash.com/photo-1507413245164-6160d8298b31',
                        'https://images.unsplash.com/photo-1576086213369-97a306d36557',
                        'https://images.unsplash.com/photo-1581093588401-fbb62a02f120'
                    ],
                    'Sports': [
                        'https://images.unsplash.com/photo-1461896836934-ffe607ba8211',
                        'https://images.unsplash.com/photo-1579952363873-27f3bade9f55',
                        'https://images.unsplash.com/photo-1535131749006-b7f58c99034b',
                        'https://images.unsplash.com/photo-1552674605-db6ffd4facb5',
                        'https://images.unsplash.com/photo-1526676338756-d708c65a0f08'
                    ],
                    'Entertainment': [
                        'https://images.unsplash.com/photo-1603739903239-8b6e64c3b185',
                        'https://images.unsplash.com/photo-1586899028174-e7098604235b',
                        'https://images.unsplash.com/photo-1496337589254-7e19d01cec44',
                        'https://images.unsplash.com/photo-1514525253161-7a46d19cd819',
                        'https://images.unsplash.com/photo-1598899134739-24c46f58b8c0'
                    ],
                    'World': [
                        'https://images.unsplash.com/photo-1451187580459-43490279c0fa',
                        'https://images.unsplash.com/photo-1526778548025-fa2f459cd5c1',
                        'https://images.unsplash.com/photo-1521295121783-8a321d551ad2',
                        'https://images.unsplash.com/photo-1502920514313-52581002a659',
                        'https://images.unsplash.com/photo-1524492412937-b28074a5d7da'
                    ]
                }
                
                if category in stock_images:
                    for img in stock_images[category]:
                        if img not in images:
                            images.append(img)
            
            # Return up to 10 unique images
            return list(dict.fromkeys(images))[:10]
            
        except Exception as e:
            print(f"Error getting images from {url}: {str(e)}")
            return images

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
                    
                    # Get multiple images
                    images = self.get_article_images(article_url, source_name, title, category)
                    
                    # Skip if no images found
                    if not images:
                        print(f"No images found for article: {title}")
                        continue
                    
                    # Add article to list
                    articles.append({
                        'Title': title,
                        'Content': content,
                        'ImageURL': '||##||'.join(images),  # Store multiple image URLs with unique delimiter
                        'Author': author,
                        'Source': source_name,
                        'Type': category,
                        'URL': article_url,
                        'Date': self.get_formatted_date()
                    })
                    
                    print(f"Added article: {title} with {len(images)} images")
                    
                except Exception as e:
                    print(f"Error processing article: {str(e)}")
                    continue
                    
            return articles
            
        except Exception as e:
            print(f"Error processing feed {feed_url}: {str(e)}")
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