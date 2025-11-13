#!/usr/bin/env python3
"""
Fetch news articles from configured RSS feeds.
Filter by keywords related to hotel and restaurant food waste.
"""

import feedparser
import yaml
import json
import os
from datetime import datetime, timedelta
from dateutil import parser as date_parser
import time
import re


def load_config():
    """Load configuration from config.yaml"""
    with open('config.yaml', 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)


def normalize_text(text):
    """Normalize text for keyword matching (lowercase, remove extra spaces)"""
    if not text:
        return ""
    return re.sub(r'\s+', ' ', text.lower().strip())


def check_keywords(text, keywords_list):
    """Check if text contains any of the keywords (case-insensitive)"""
    normalized_text = normalize_text(text)
    matched_keywords = []

    for keyword in keywords_list:
        if normalize_text(keyword) in normalized_text:
            matched_keywords.append(keyword)

    return matched_keywords


def fetch_rss_feed(source):
    """Fetch articles from a single RSS feed"""
    print(f"Fetching from {source['name']}...")

    articles = []

    # Add User-Agent header to avoid being blocked
    import requests
    headers = {
        'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    }

    try:
        # Fetch RSS feed with headers
        response = requests.get(source['url'], headers=headers, timeout=15)
        response.raise_for_status()

        # Parse the fetched content
        feed = feedparser.parse(response.content)

        if not feed.entries:
            print(f"  No entries found in feed")
            return []

    except Exception as e:
        print(f"  Error fetching feed: {e}")
        return []

    # Get all keywords for filtering
    config = load_config()
    all_keywords = config['keywords']['english'] + config['keywords']['chinese']

    for entry in feed.entries:
        try:
            # Combine title and description for keyword matching
            title = entry.title if hasattr(entry, 'title') else ''
            description = entry.summary if hasattr(entry, 'summary') else ''

            # Also check content if available
            content = ''
            if hasattr(entry, 'content'):
                content = ' '.join([c.value for c in entry.content if hasattr(c, 'value')])

            full_text = f"{title} {description} {content}"

            # Check if article matches keywords
            matched_keywords = check_keywords(full_text, all_keywords)

            # Only include articles that match at least one keyword
            if not matched_keywords:
                continue

            # Parse published date
            pub_date = None
            if hasattr(entry, 'published'):
                try:
                    pub_date = date_parser.parse(entry.published)
                except:
                    pass

            if not pub_date and hasattr(entry, 'updated'):
                try:
                    pub_date = date_parser.parse(entry.updated)
                except:
                    pass

            if not pub_date:
                pub_date = datetime.now()

            # Extract article data
            article = {
                'title': title,
                'description': description[:500] if description else '',  # Limit description length
                'link': entry.link if hasattr(entry, 'link') else '',
                'published': pub_date.isoformat(),
                'source_name': source['name'],
                'source_category': source['category'],
                'language': source['language'],
                'matched_keywords': matched_keywords,
                'author': entry.author if hasattr(entry, 'author') else '',
            }

            articles.append(article)

        except Exception as e:
            print(f"  Warning: Failed to parse entry: {e}")
            continue

    print(f"  Found {len(articles)} relevant articles")
    return articles


def fetch_all_news(config):
    """Fetch news from all configured RSS sources"""
    all_articles = []

    for source in config['rss_sources']:
        try:
            articles = fetch_rss_feed(source)
            all_articles.extend(articles)
            # Be nice to servers
            time.sleep(1)
        except Exception as e:
            print(f"Error fetching from {source['name']}: {e}")
            continue

    return all_articles


def filter_by_date(articles, lookback_days):
    """Filter articles published within the lookback period"""
    cutoff_date = datetime.now() - timedelta(days=lookback_days)

    filtered = []
    for article in articles:
        try:
            pub_date = date_parser.parse(article['published'])
            if pub_date.replace(tzinfo=None) >= cutoff_date:
                filtered.append(article)
        except:
            # If date parsing fails, include the article anyway
            filtered.append(article)

    return filtered


def remove_duplicates(articles):
    """Remove duplicate articles based on title similarity"""
    seen_titles = set()
    unique_articles = []

    for article in articles:
        # Normalize title for comparison
        normalized_title = normalize_text(article['title'])

        # Check if we've seen a very similar title
        is_duplicate = False
        for seen_title in seen_titles:
            # Calculate simple similarity (word overlap)
            title_words = set(normalized_title.split())
            seen_words = set(seen_title.split())

            if len(title_words) > 0 and len(seen_words) > 0:
                overlap = len(title_words & seen_words)
                similarity = overlap / min(len(title_words), len(seen_words))

                if similarity > 0.7:  # 70% similarity threshold
                    is_duplicate = True
                    break

        if not is_duplicate:
            seen_titles.add(normalized_title)
            unique_articles.append(article)

    return unique_articles


def save_articles(articles, output_file='data/articles.json'):
    """Save articles to JSON file"""
    os.makedirs(os.path.dirname(output_file), exist_ok=True)

    data = {
        'fetched_at': datetime.now().isoformat(),
        'article_count': len(articles),
        'articles': articles
    }

    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    print(f"\nSaved {len(articles)} articles to {output_file}")


def main():
    """Main execution function"""
    print("🍽️ Starting news fetch for Hotel Food Waste Newsletter...\n")

    # Load configuration
    config = load_config()

    # Fetch all articles
    print("Fetching from RSS sources...")
    all_articles = fetch_all_news(config)

    # Filter by date
    lookback_days = config['newsletter']['lookback_days']
    recent_articles = filter_by_date(all_articles, lookback_days)

    # Remove duplicates
    unique_articles = remove_duplicates(recent_articles)

    print(f"\n{'='*60}")
    print(f"Total articles fetched: {len(all_articles)}")
    print(f"Articles from last {lookback_days} days: {len(recent_articles)}")
    print(f"Unique articles after deduplication: {len(unique_articles)}")
    print(f"{'='*60}")

    # Show category breakdown
    categories = {}
    for article in unique_articles:
        cat = article['source_category']
        categories[cat] = categories.get(cat, 0) + 1

    print("\nArticles by category:")
    for cat, count in sorted(categories.items()):
        print(f"  {cat}: {count}")

    # Save to file
    save_articles(unique_articles)

    return unique_articles


if __name__ == '__main__':
    main()
