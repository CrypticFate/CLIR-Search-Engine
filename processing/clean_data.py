import json
import re
import os

def clean_string(text):
    if not text:
        return ""
    # Basic cleaning
    text = re.sub(r'\s+', ' ', text).strip()
    return text

def process_file(input_file, output_file, start_id=0):
    if not os.path.exists(input_file):
        print(f"File not found: {input_file}")
        return start_id

    with open(input_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
        
    print(f"Loaded {len(data)} articles from {input_file}")
    
    unique_data = {}
    for item in data:
        # Key by URL to remove duplicates
        url = item.get('url', '').strip()
        if url:
            unique_data[url] = item
    
    print(f"Unique articles: {len(unique_data)}")
    
    cleaned_articles = []
    current_id = start_id
    
    for url, item in unique_data.items():
        title = clean_string(item.get('title', ''))
        body = clean_string(item.get('body', ''))
        date = clean_string(item.get('date', ''))
        lang = item.get('language', 'en')
        
        if len(body) < 50: # Filter short contents
            continue
            
        cleaned_articles.append({
            "id": current_id,
            "url": url,
            "title": title,
            "body": body,
            "date": date,
            "language": lang
        })
        current_id += 1
        
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(cleaned_articles, f, ensure_ascii=False, indent=2)
        
    print(f"Saved {len(cleaned_articles)} cleaned articles to {output_file}")
    return current_id

if __name__ == "__main__":
    # English
    next_id = process_file("english_news.json", "clean_english.json", 0)
    # Bangla
    process_file("bangla_news.json", "clean_bangla.json", next_id)
