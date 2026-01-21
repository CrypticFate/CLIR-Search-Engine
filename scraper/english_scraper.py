from scraper.english_scrapers import (
    TheDailyStarScraper, 
    DhakaTribuneScraper, 
    TBSNewsScraper, 
    DailyObserverScraper, 
    BSSNewsScraper
)
import concurrent.futures

def scrape_english():
    scrapers = [
        TheDailyStarScraper(),
        DhakaTribuneScraper(),
        TBSNewsScraper(),
        DailyObserverScraper(),
        BSSNewsScraper()
    ]
    
    # We can run them in parallel or sequential. 
    # Sequential is safer for debugging but parallel is faster.
    # Given the requirements, let's try sequential first to avoid overwhelming stdout.
    # Or parallel but handle output.
    
    all_data = []
    existing_urls = set()
    
    # Load existing data
    import json
    import os
    
    data_file = 'english_news.json'
    if os.path.exists(data_file):
        try:
            with open(data_file, 'r', encoding='utf-8') as f:
                all_data = json.load(f)
                for item in all_data:
                    existing_urls.add(item['url'])
        except Exception as e:
            print(f"Error loading existing data: {e}")
            
    for scraper in scrapers:
        print(f"\n--- Starting Scraper: {scraper.name} ---")
        try:
            # Pass existing URLs to avoid duplicates
            new_data = scraper.scrape(max_articles=500, existing_urls=existing_urls)
            all_data.extend(new_data)
            # Update existing_urls for next scraper (though urls unlikely to overlap across sources)
            for item in new_data:
                existing_urls.add(item['url'])
                
            # Intermediate save
            with open(data_file, 'w', encoding='utf-8') as f:
                json.dump(all_data, f, ensure_ascii=False, indent=2)
                
        except Exception as e:
            print(f"Error executing scraper {scraper.name}: {e}")
        print(f"--- Finished Scraper: {scraper.name} ---\n")

if __name__ == "__main__":
    scrape_english()
