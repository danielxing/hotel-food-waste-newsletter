#!/usr/bin/env python3
"""
Rank and score articles based on relevance, recency, and source quality.
"""

import json
import yaml
from datetime import datetime
from dateutil import parser as date_parser
import re


def load_config():
    """Load configuration from config.yaml"""
    with open('config.yaml', 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)


def load_articles(input_file='data/articles.json'):
    """Load articles from JSON file"""
    with open(input_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    return data['articles']


def normalize_text(text):
    """Normalize text for keyword matching"""
    if not text:
        return ""
    return re.sub(r'\s+', ' ', text.lower().strip())


def calculate_keyword_score(article, config):
    """Calculate score based on keyword matches"""
    keywords_config = config['keywords']
    ranking_config = config['ranking']

    # Define primary keywords (most important)
    primary_keywords = [
        'hotel food waste',
        'restaurant food waste',
        'hospitality food waste',
        '酒店食物浪费',
        '餐饮浪费',
    ]

    # Define secondary keywords
    secondary_keywords = [
        'food waste',
        'food wastage',
        'reduce food waste',
        'food loss',
        'zero waste',
        'waste reduction',
        'food recovery',
        '食物浪费',
        '食品浪费',
        '减少浪费',
    ]

    matched = article.get('matched_keywords', [])
    matched_normalized = [normalize_text(k) for k in matched]

    score = 0.0

    # Score primary keywords
    for keyword in primary_keywords:
        if normalize_text(keyword) in matched_normalized:
            score += ranking_config['keyword_scores']['primary']

    # Score secondary keywords
    for keyword in secondary_keywords:
        if normalize_text(keyword) in matched_normalized:
            score += ranking_config['keyword_scores']['secondary']

    # Score other keywords
    other_matches = len(matched) - score / ranking_config['keyword_scores']['general']
    score += other_matches * ranking_config['keyword_scores']['general']

    return min(score, 10.0)  # Cap at 10


def calculate_recency_score(article):
    """Calculate score based on article recency (0-10)"""
    try:
        pub_date = date_parser.parse(article['published'])
        now = datetime.now(pub_date.tzinfo) if pub_date.tzinfo else datetime.now()

        # Calculate hours since publication
        time_diff = (now - pub_date).total_seconds() / 3600  # hours

        # Score decreases with time
        # 0-6 hours: 10 points
        # 6-12 hours: 8 points
        # 12-24 hours: 6 points
        # 24-48 hours: 4 points
        # 48+ hours: 2 points

        if time_diff < 6:
            return 10.0
        elif time_diff < 12:
            return 8.0
        elif time_diff < 24:
            return 6.0
        elif time_diff < 48:
            return 4.0
        else:
            return 2.0

    except:
        return 5.0  # Default middle score if date parsing fails


def calculate_source_score(article, config):
    """Calculate score based on source category (0-10)"""
    ranking_config = config['ranking']
    category = article.get('source_category', 'international')

    # Get weight from config
    weight = ranking_config['source_weights'].get(category, 1.0)

    # Base score of 5, multiplied by weight, capped at 10
    return min(5.0 * weight, 10.0)


def calculate_total_score(article, config):
    """Calculate total weighted score for an article"""
    ranking_config = config['ranking']

    # Calculate individual scores (0-10 each)
    keyword_score = calculate_keyword_score(article, config)
    recency_score = calculate_recency_score(article)
    source_score = calculate_source_score(article, config)

    # Calculate weighted total
    total_score = (
        keyword_score * ranking_config['keyword_weight'] +
        recency_score * ranking_config['recency_weight'] +
        source_score * ranking_config['source_weight']
    )

    return {
        'total_score': round(total_score, 2),
        'keyword_score': round(keyword_score, 2),
        'recency_score': round(recency_score, 2),
        'source_score': round(source_score, 2),
    }


def rank_articles(articles, config):
    """Rank articles by calculated scores"""
    scored_articles = []

    for article in articles:
        scores = calculate_total_score(article, config)

        # Add scores to article
        article_with_score = article.copy()
        article_with_score.update(scores)

        scored_articles.append(article_with_score)

    # Sort by total score (highest first)
    scored_articles.sort(key=lambda x: x['total_score'], reverse=True)

    return scored_articles


def select_top_articles(ranked_articles, config):
    """Select top N articles ensuring category diversity"""
    top_count = config['newsletter']['top_count']

    # First, ensure we have at least one article from each category if possible
    categories = ['international', 'industry', 'chinese', 'academic']
    selected = []
    remaining = ranked_articles.copy()

    # Try to get at least one from each category
    for category in categories:
        category_articles = [a for a in remaining if a['source_category'] == category]
        if category_articles:
            best = category_articles[0]
            selected.append(best)
            remaining.remove(best)

    # Fill remaining slots with highest scoring articles
    while len(selected) < top_count and remaining:
        selected.append(remaining.pop(0))

    # Sort final selection by score
    selected.sort(key=lambda x: x['total_score'], reverse=True)

    return selected[:top_count]


def save_ranked_articles(articles, output_file='data/ranked_articles.json'):
    """Save ranked articles to JSON file"""
    data = {
        'ranked_at': datetime.now().isoformat(),
        'article_count': len(articles),
        'articles': articles
    }

    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    print(f"Saved {len(articles)} ranked articles to {output_file}")


def main():
    """Main execution function"""
    print("📊 Starting article ranking...\n")

    # Load config and articles
    config = load_config()
    articles = load_articles()

    if not articles:
        print("No articles to rank!")
        return []

    # Rank all articles
    print(f"Ranking {len(articles)} articles...")
    ranked_articles = rank_articles(articles, config)

    # Select top articles
    top_count = config['newsletter']['top_count']
    top_articles = select_top_articles(ranked_articles, config)

    print(f"\n{'='*60}")
    print(f"Selected top {len(top_articles)} articles:")
    print(f"{'='*60}\n")

    for i, article in enumerate(top_articles, 1):
        print(f"{i}. [{article['source_category']}] {article['title'][:60]}...")
        print(f"   Score: {article['total_score']} (K:{article['keyword_score']}, "
              f"R:{article['recency_score']}, S:{article['source_score']})")
        print(f"   Source: {article['source_name']}")
        print(f"   Keywords: {', '.join(article['matched_keywords'][:3])}...")
        print()

    # Save ranked articles
    save_ranked_articles(top_articles)

    return top_articles


if __name__ == '__main__':
    main()
