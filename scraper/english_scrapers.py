import re
from .base_scraper import BaseScraper
from .utils import get_soup, clean_text

class DhakaTribuneScraper(BaseScraper):
    def __init__(self):
        super().__init__("Dhaka Tribune", "https://www.dhakatribune.com/latest-news", "en")

    def get_next_page_url(self, page_num):
        return f"{self.base_url}?page={page_num}"

    def get_article_links(self, soup):
        links = set()
        # Look for links in listing containers
        # Common pattern: class="listing_news_holder" or inside cards
        for a in soup.find_all('a', href=True):
            href = a['href']
            # DT pattern: /section/date/title or similar. Not strictly /news/
            # Ex: https://www.dhakatribune.com/bangladesh/politics/337189/some-title
            if re.search(r'/\d+/', href) and len(href.split('/')) > 4:
                 links.add(self._make_absolute(href))
        return list(links)

    def parse_article(self, soup, url):
        # Title
        title = ""
        h1 = soup.find('h1')
        if h1:
            title = h1.get_text(strip=True)

        # Date
        date_str = ""
        time_tag = soup.find('time')
        if time_tag:
            date_str = time_tag.get_text(strip=True)

        # Body
        body_text = ""
        # Try common content divs
        content_div = soup.find('div', class_='jw_article_body')
        if not content_div:
            content_div = soup.find('div', class_='content_div')
        if not content_div:
            content_div = soup.find('article')
        
        if content_div:
            # removing unwanted elements like scripts, ads
            for tag in content_div(['script', 'style', 'div', 'aside']):
                tag.decompose()
            body_text = clean_text(content_div.get_text())

        return {
            "url": url,
            "title": title,
            "body": body_text,
            "date": date_str,
            "source": self.name,
            "language": self.lang
        }

    def _make_absolute(self, href):
        if href.startswith('/'):
            return f"https://www.dhakatribune.com{href}"
        return href


class TBSNewsScraper(BaseScraper):
    def __init__(self):
        super().__init__("The Business Standard", "https://www.tbsnews.net/latest", "en")

    def get_next_page_url(self, page_num):
        # Drupal pagination typically ?page=1 for 2nd page (0-indexed usually, but verifies)
        # Check standard: ?page=0 is first? often page=1.
        return f"{self.base_url}?page={page_num}"

    def get_article_links(self, soup):
        links = set()
        # TBS links: /news/category/title-id
        for a in soup.find_all('a', href=True):
            href = a['href']
            # Avoid tag links, author links, etc.
            if '/news/' in href or '/bangladesh/' in href or '/economy/' in href:
                 if href.count('/') >= 2: 
                     links.add(self._make_absolute(href))
        return list(links)

    def parse_article(self, soup, url):
        title = ""
        h1 = soup.find('h1')
        if h1:
            title = h1.get_text(strip=True)

        date_str = ""
        # Often in 'date-display-single'
        date_div = soup.find('span', class_='date-display-single')
        if date_div:
            date_str = date_div.get_text(strip=True)

        body_text = ""
        # TBS content is usually in .section-content or .field-name-body
        div = soup.find('div', class_='field-name-body')
        if not div:
            div = soup.find('div', class_='section-content')
        
        if div:
            for tag in div(['script', 'style', 'div']): # exclude nested divs mostly
                 tag.decompose()
            body_text = clean_text(div.get_text())

        return {
            "url": url,
            "title": title,
            "body": body_text,
            "date": date_str,
            "source": self.name,
            "language": self.lang
        }

    def _make_absolute(self, href):
        if href.startswith('/'):
            return f"https://www.tbsnews.net{href}"
        return href


class DailyObserverScraper(BaseScraper):
    def __init__(self):
        # Trying a category processing approach since homepage is mixed
        super().__init__("Daily Observer", "https://www.observerbd.com/menu/186", "en") # 186 = National

    def get_next_page_url(self, page_num):
        # Observer might not support easy pagination parameters on category pages easily inferred.
        # But let's try standard parameters just in case, or stick to first page + following links.
        # If pagination fails, we just get page 1 repeatedly (handled by dup url check).
        # Actually Observer likely uses POST or unique URLs. 
        # For this assignment, 1 page of 'National' matches might be ~20 items. 
        # We might need multiple categories if pagination doesn't work.
        # Let's try to scrape multiple categories if needed.
        # For now: return base_url if page_num == 1 else None or handle differently.
        # Actually BaseScraper calls get_next_page_url(page).
        # We'll switch categories based on page_num? Hacky but works.
        cats = [186, 187, 191, 201] # National, International, Business, Sports
        if page_num <= len(cats):
            cid = cats[page_num-1]
            return f"https://www.observerbd.com/menu/{cid}"
        return None

    def get_article_links(self, soup):
        links = set()
        for a in soup.find_all('a', href=True):
            href = a['href']
            # https://www.observerbd.com/news/562931
            if '/news/' in href:
                links.add(self._make_absolute(href))
        return list(links)

    def parse_article(self, soup, url):
        title = ""
        h1 = soup.find('h1')
        if h1:
            title = h1.get_text(strip=True)

        date_str = ""
        # Observer simple layout
        
        body_text = ""
        # No distinct class usually, just some div.
        # Try to find a div containing specific text or structure? 
        # Often logic is: find h1, parent, then text.
        # Let's try heuristic: huge block of text.
        # Or `id='myText'` (Jugantor specific?)
        # Let's assume standard paragraphs.
        
        # fallback: find all p
        ps = soup.find_all('p')
        content = " ".join([p.get_text() for p in ps])
        body_text = clean_text(content)

        return {
            "url": url,
            "title": title,
            "body": body_text,
            "date": date_str,
            "source": self.name,
            "language": self.lang
        }

    def _make_absolute(self, href):
        if href.startswith('/'):
            return f"https://www.observerbd.com{href}"
        if not href.startswith('http'):
            return f"https://www.observerbd.com/{href}"
        return href


class BSSNewsScraper(BaseScraper):
    def __init__(self):
        super().__init__("BSS News", "https://www.bssnews.net/news/national", "en")

    def get_next_page_url(self, page_num):
        # BSS uses ?page=X
        return f"{self.base_url}?page={page_num}"

    def get_article_links(self, soup):
        links = set()
        # https://www.bssnews.net/news/352779
        # or /news-flash/
        for a in soup.find_all('a', href=True):
            href = a['href']
            if ('/news/' in href or '/news-flash/' in href) and re.search(r'\d+$', href):
                links.add(self._make_absolute(href))
        return list(links)

    def parse_article(self, soup, url):
        title = ""
        h1 = soup.find('h1') # Inside article usually
        if not h1:
             h1 = soup.find('h2', class_='title')
        if h1:
            title = h1.get_text(strip=True)

        date_str = ""
        
        body_text = ""
        # BSS: .news-details or .news-content
        div = soup.find('div', class_='news-details')
        if not div:
             div = soup.find('div', class_='news-content')
        
        if div:
            body_text = clean_text(div.get_text())

        return {
            "url": url,
            "title": title,
            "body": body_text,
            "date": date_str,
            "source": self.name,
            "language": self.lang
        }

    def _make_absolute(self, href):
        if href.startswith('/'):
            return f"https://www.bssnews.net{href}"
        return href

class TheDailyStarScraper(BaseScraper):
    def __init__(self):
        super().__init__("The Daily Star", "https://www.thedailystar.net/todays-news", "en")

    def get_next_page_url(self, page_num):
        return f"{self.base_url}?page={page_num}"

    def get_article_links(self, soup):
        links = set()
        # Updated selector based on debug output
        for a in soup.select('h3.card-title a'):
            href = a['href']
            links.add(self._make_absolute(href))
        # Also check for standard generic links just in case
        for a in soup.select('h4.title a'): 
             href = a['href']
             links.add(self._make_absolute(href))
        return list(links)

    def parse_article(self, soup, url):
        title = ""
        h1 = soup.find('h1', itemprop='headline')
        if not h1:
            h1 = soup.find('h1')
        if h1:
            title = h1.get_text(strip=True)
            
        date_str = ""
        
        body_text = ""
        div = soup.find('div', class_='field-name-body')
        if not div:
            div = soup.find('div', class_='article-body')
        
        if div:
            for tag in div(['script', 'style']):
                tag.decompose()
            body_text = clean_text(div.get_text())
            
        return {
            "url": url,
            "title": title,
            "body": body_text,
            "date": date_str,
            "source": self.name,
            "language": self.lang
        }

    def _make_absolute(self, href):
        if href.startswith('/'):
            return f"https://www.thedailystar.net{href}"
        return href
