import re
from .base_scraper import BaseScraper
from .utils import get_soup, clean_text
from urllib.parse import urlparse, parse_qs

class JugantorScraper(BaseScraper):
    def __init__(self):
        super().__init__("Jugantor", "https://www.jugantor.com", "bn")
        self.queries = [
            "site:jugantor.com",
            "site:jugantor.com bangladesh",
            "site:jugantor.com national",
            "site:jugantor.com sports",
            "site:jugantor.com international"
        ]

    def get_article_links(self, soup):
        return []
    
    def parse_article(self, soup, url):
        title = ""
        h1 = soup.find('h1')
        if h1:
            title = h1.get_text(strip=True)

        body_text = ""
        # Proven selectors
        div = soup.find('div', id='myText')
        if not div:
            div = soup.find('div', class_='desktopDetailBody')
        if not div:
            div = soup.find('div', class_='detailBody')
        
        if div:
            for tag in div(['script', 'style']):
                tag.decompose()
            body_text = clean_text(div.get_text())

        return {
            "url": url,
            "title": title,
            "body": body_text,
            "date": "",
            "source": self.name,
            "language": self.lang
        }
        
    def get_next_page_url(self, page_num):
        idx = page_num - 1
        if idx < len(self.queries):
            q = self.queries[idx]
            return f"https://news.google.com/rss/search?q={q}+when:7d&hl=bn&gl=BD&ceid=BD:bn"
        return None
    
    def _make_absolute(self, href):
        return href



class ProthomAloScraper(BaseScraper):
    def __init__(self):
        super().__init__("Prothom Alo", "https://www.prothomalo.com", "bn")
        # Direct S3 feed + GN fallback
        self.feed_url = "https://prod-qt-images.s3.amazonaws.com/production/prothomalo-bangla/feed.xml"
        self.queries = [
            "site:prothomalo.com",
            "site:prothomalo.com bangladesh", 
            "site:prothomalo.com international"
        ]

    def get_article_links(self, soup):
        links = set()
        # Atom parsing (Direct Feed)
        for entry in soup.find_all('entry'):
            link_tag = entry.find('link', rel='alternate')
            if link_tag and link_tag.has_attr('href'):
                links.add(link_tag['href'])
                
        # RSS parsing (Google News fallback)
        for item in soup.find_all('item'):
            link = item.find('link')
            if link:
                url = link.get_text(strip=True)
                if not url and link.next_sibling:
                     url = link.next_sibling.strip()
                if url:
                    links.add(url)
        return list(links)

    def parse_article(self, soup, url):
        title = ""
        h1 = soup.find('h1')
        if h1:
            title = h1.get_text(strip=True)

        body_text = ""
        # Content wrappers
        div = soup.find('div', class_='story-details')
        if not div:
             div = soup.find('div', class_='story-content')
        if not div:
             div = soup.find('div', class_='story-element')
        
        if div:
             # Remove scripts/styles
            for tag in div(['script', 'style']):
                tag.decompose()
            body_text = clean_text(div.get_text())

        return {
            "url": url,
            "title": title,
            "body": body_text,
            "date": "",
            "source": self.name,
            "language": self.lang
        }

    def get_next_page_url(self, page_num):
        if page_num == 1:
            return self.feed_url
        
        # Fallback to GN RSS for subsequent pages
        idx = page_num - 2
        if idx < len(self.queries):
             q = self.queries[idx]
             return f"https://news.google.com/rss/search?q={q}+when:7d&hl=bn&gl=BD&ceid=BD:bn"
        return None

    def _make_absolute(self, href):
        return href



class IttefaqScraper(BaseScraper):
    def __init__(self):
        super().__init__("Ittefaq", "https://www.ittefaq.com.bd/national", "bn")

    def get_article_links(self, soup):
        links = set()
        for a in soup.find_all('a', href=True):
            href = a['href']
            # /national/1234/...
            if re.search(r'/\d+/', href):
                links.add(self._make_absolute(href))
        return list(links)

    def parse_article(self, soup, url):
        title = ""
        h1 = soup.find('h1')
        if h1:
            title = h1.get_text(strip=True)

        body_text = ""
        # Ittefaq uses .content_detail_inner or .content_detail or .dtl_content
        # Ittefaq uses .jw_article_body, .content_detail_inner or .content_detail
        div = soup.find('div', class_='jw_article_body')
        if not div:
             div = soup.find('div', itemprop='articleBody')
        if not div:
             div = soup.find('div', class_='content_detail_inner')
        if not div:
             div = soup.find('div', class_='content_detail_each_group')
        if not div:
             div = soup.find('div', class_='content_detail')
            
        if div:
            for tag in div(['script', 'style', 'div']): # remove related news divs
                tag.decompose()
            body_text = clean_text(div.get_text())

        return {
            "url": url,
            "title": title,
            "body": body_text,
            "date": "",
            "source": self.name,
            "language": self.lang
        }

    def get_next_page_url(self, page_num):
        # ?page=2
        return f"{self.base_url}?page={page_num}"
        
    def _make_absolute(self, href):
        if href.startswith('//'):
            return f"https:{href}"
        if href.startswith('/'):
            return f"https://www.ittefaq.com.bd{href}"
        return href


class SamakalScraper(BaseScraper):
    def __init__(self):
        super().__init__("Samakal", "https://samakal.com/bangladesh", "bn")

    def get_article_links(self, soup):
        links = set()
        for a in soup.find_all('a', href=True):
            href = a['href']
             # /bangladesh/article/
            if '/article/' in href:
                links.add(self._make_absolute(href))
        return list(links)

    def parse_article(self, soup, url):
        title = ""
        h1 = soup.find('h1')
        if h1:
            title = h1.get_text(strip=True)
            
        body_text = ""
        # .description
        div = soup.find('div', class_='dNewsDesc')
        if not div:
            div = soup.find('div', class_='story-content')
        if not div:
            div = soup.find('div', class_='description')
        if not div:
             div = soup.find('div', class_='news-content')
        if not div:
             div = soup.find('div', class_='content-details')
        
        if div:
            for tag in div(['script', 'style']):
                tag.decompose()
            body_text = clean_text(div.get_text())
            
        return {
            "url": url,
            "title": title,
            "body": body_text,
            "date": "",
            "source": self.name,
            "language": self.lang
        }

    def get_next_page_url(self, page_num):
        # ?page=2
        return f"{self.base_url}?page={page_num}"

    def _make_absolute(self, href):
        if href.startswith('/'):
            return f"https://samakal.com{href}"
        return href


class ManabZaminScraper(BaseScraper):
    def __init__(self):
        super().__init__("Manab Zamin", "https://mzamin.com", "bn")
        # Rotational queries for Google News RSS
        # Bing RSS for Manab Zamin
        self.queries = [
            "https://www.bing.com/news/search?q=site:mzamin.com&format=rss"
        ]

    def get_article_links(self, soup):
        links = set()
        # Bing News RSS parsing
        for item in soup.find_all('item'):
            link = item.find('link')
            if link:
                txt = link.get_text(strip=True)
                if not txt and link.next_sibling:
                     txt = link.next_sibling.strip()
                
                if txt:
                   # Extract 'url' param from Bing apiclick
                    try:
                        parsed = urlparse(txt)
                        if 'apiclick' in parsed.path:
                            qs = parse_qs(parsed.query)
                            if 'url' in qs:
                                real_url = qs['url'][0]
                                links.add(real_url)
                    except:
                        pass
        return list(links)

    def parse_article(self, soup, url):
        title = ""
        h1 = soup.find('h1')
        if h1:
            title = h1.get_text(strip=True)

        body_text = ""
        # Bootstrap columns: col-sm-10 offset-sm-1 fs-5 lh-base mt-4 mb-5
        # Use CSS selector for partial class match
        div = soup.select_one('div.col-sm-10.offset-sm-1')
        if not div:
             div = soup.find('div', id='details')
        if not div:
             div = soup.find('div', class_='details')
        
        if div:
            for tag in div(['script', 'style']):
                tag.decompose()
            body_text = clean_text(div.get_text())

        return {
            "url": url,
            "title": title,
            "body": body_text,
            "date": "",
            "source": self.name,
            "language": self.lang
        }

    def get_next_page_url(self, page_num):
        idx = page_num - 1
        if idx < len(self.queries):
            return self.queries[idx]
        return None

    def _make_absolute(self, href):
        return href
