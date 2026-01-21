import time
import requests
from abc import ABC, abstractmethod
from scraper.utils import get_soup, clean_text

class BaseScraper(ABC):
    def __init__(self, name, base_url, lang):
        self.name = name
        self.base_url = base_url
        self.lang = lang
        self.visited = set()
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })

    def get_soup(self, url):
        try:
            response = self.session.get(url, timeout=15)
            # Handle checks
            if response.status_code == 404:
                print(f"[{self.name}] 404 Not Found: {url}")
                return None
            response.raise_for_status()
            return get_soup(url) # Using utils get_soup or just soup here? 
            # utils.get_soup does requests.get again. 
            # Let's just reuse utils.get_soup but maybe passed session would be better? 
            # For now relying on utils.get_soup is fine but it creates new connection every time.
            # To be optimal, we should move get_soup logic here or use requests.Session.
            # Let's use self.session.
        except Exception as e:
            print(f"[{self.name}] Error fetching {url}: {e}")
            return None
            
    def get_soup_session(self, url):
        try:
            response = self.session.get(url, timeout=15)
            response.raise_for_status()
            from bs4 import BeautifulSoup
            return BeautifulSoup(response.content, 'html.parser')
        except Exception as e:
            print(f"[{self.name}] Error fetching {url}: {e}")
            return None

    @abstractmethod
    def get_article_links(self, soup):
        """Extracts article links from a listing page soup."""
        pass

    @abstractmethod
    def parse_article(self, soup, url):
        """Parses a single article page."""
        pass
    
    @abstractmethod
    def get_next_page_url(self, page_num):
        """Returns the URL for the next page given a page number (1-based or 0-based)."""
        pass

    def scrape(self, max_articles=500, existing_urls=set()):
        collected = []
        page = 1
        self.visited = set(existing_urls)
        
        print(f"Starting scrape for {self.name}...")
        
        while len(collected) < max_articles:
            url = self.get_next_page_url(page)
            if not url:
                break
            
            print(f"[{self.name}] Scraping Page {page}: {url}")
            soup = self.get_soup_session(url)
            if not soup:
                break
                
            links = self.get_article_links(soup)
            if not links:
                print(f"[{self.name}] No links found on page {page}.")
                # Break or continue? Some pages might be empty. Let's try one more page then break?
                # For safety, let's just continue, maybe next page has content.
                # But to avoid infinite loops:
                if page > 500: break 
            
            new_links = [l for l in links if l not in self.visited]
            print(f"[{self.name}] Found {len(new_links)} new links")
            
            if not new_links and page > 50: # If deep in and no new links, maybe done?
                break

            for link in new_links:
                if len(collected) >= max_articles:
                    break
                
                # Check if absolute or relative
                if not link.startswith('http'):
                    link = self.base_url + link
                    
                if link in self.visited:
                    continue

                print(f"[{self.name}] Processing: {link}")
                article_soup = self.get_soup_session(link)
                if article_soup:
                    data = self.parse_article(article_soup, link)
                    if data:
                        data['source'] = self.name
                        data['language'] = self.lang
                        collected.append(data)
                        self.visited.add(link)
                
                time.sleep(0.5)
            
            page += 1
            time.sleep(1)
            
        print(f"[{self.name}] Finished. Collected {len(collected)} articles.")
        return collected
