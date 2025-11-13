#!/usr/bin/env python3
"""
Generate HTML newsletter from ranked articles.
Supports bilingual (Chinese/English) display.
"""

import json
import yaml
from datetime import datetime
from dateutil import parser as date_parser
import os


def load_config():
    """Load configuration from config.yaml"""
    with open('config.yaml', 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)


def load_ranked_articles(input_file='data/ranked_articles.json'):
    """Load ranked articles from JSON file"""
    with open(input_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    return data['articles']


def format_time_ago(published_str):
    """Format published time as 'X hours ago' or 'X days ago'"""
    try:
        pub_date = date_parser.parse(published_str)
        now = datetime.now(pub_date.tzinfo) if pub_date.tzinfo else datetime.now()

        time_diff = (now - pub_date).total_seconds()
        hours = time_diff / 3600
        days = time_diff / 86400

        if hours < 1:
            minutes = int(time_diff / 60)
            return f"{minutes}分钟前 | {minutes}m ago"
        elif hours < 24:
            return f"{int(hours)}小时前 | {int(hours)}h ago"
        else:
            return f"{int(days)}天前 | {int(days)}d ago"
    except:
        return "最近 | Recently"


def group_by_category(articles):
    """Group articles by their source category"""
    categories = {
        'international': [],
        'industry': [],
        'chinese': [],
        'academic': []
    }

    for article in articles:
        cat = article.get('source_category', 'international')
        if cat in categories:
            categories[cat].append(article)

    return categories


def generate_article_html(article, index):
    """Generate HTML for a single article"""
    time_ago = format_time_ago(article['published'])

    # Truncate description if too long
    description = article.get('description', '')
    if len(description) > 200:
        description = description[:200] + '...'

    keywords = ', '.join(article.get('matched_keywords', [])[:3])

    html = f"""
    <div class="article">
      <div class="article-header">
        <span class="article-number">{index}</span>
        <div class="article-meta">
          <span class="source">{article['source_name']}</span>
          <span class="time">{time_ago}</span>
        </div>
      </div>
      <h3 class="article-title">
        <a href="{article['link']}" target="_blank">{article['title']}</a>
      </h3>
      <p class="article-description">{description}</p>
      <div class="article-footer">
        <span class="keywords">🏷️ {keywords}</span>
        <span class="score">Score: {article['total_score']}</span>
      </div>
    </div>
    """
    return html


def generate_category_section(category_name, articles, config):
    """Generate HTML for a category section"""
    if not articles:
        return ""

    # Get display name from config
    display_name = config['newsletter']['categories'].get(category_name, category_name)

    articles_html = '\n'.join([
        generate_article_html(article, i+1)
        for i, article in enumerate(articles)
    ])

    html = f"""
    <div class="category-section">
      <h2 class="category-title">{display_name}</h2>
      <div class="articles">
        {articles_html}
      </div>
    </div>
    """
    return html


def generate_newsletter_html(articles, config):
    """Generate complete newsletter HTML"""
    theme = config['newsletter']['theme']
    title = config['newsletter']['title']

    # Current date
    today = datetime.now().strftime('%Y-%m-%d')
    weekday_cn = ['星期一', '星期二', '星期三', '星期四', '星期五', '星期六', '星期日']
    weekday_en = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    weekday = weekday_cn[datetime.now().weekday()] + ' | ' + weekday_en[datetime.now().weekday()]

    # Group articles by category
    grouped = group_by_category(articles)

    # Generate category sections
    sections_html = '\n'.join([
        generate_category_section(cat, arts, config)
        for cat, arts in grouped.items()
        if arts  # Only include non-empty categories
    ])

    # Statistics
    total_articles = len(articles)
    categories_count = len([cat for cat, arts in grouped.items() if arts])

    html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{title} - {today}</title>
  <style>
    * {{
      margin: 0;
      padding: 0;
      box-sizing: border-box;
    }}

    body {{
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", sans-serif;
      background: {theme['background']};
      color: {theme['text']};
      line-height: 1.6;
      padding: 20px;
    }}

    .container {{
      max-width: 800px;
      margin: 0 auto;
      background: white;
      border-radius: 12px;
      box-shadow: 0 2px 10px rgba(0,0,0,0.1);
      overflow: hidden;
    }}

    .header {{
      background: linear-gradient(135deg, {theme['primary']} 0%, {theme['secondary']} 100%);
      color: white;
      padding: 40px 30px;
      text-align: center;
    }}

    .header h1 {{
      font-size: 28px;
      margin-bottom: 10px;
      font-weight: 600;
    }}

    .header .subtitle {{
      font-size: 14px;
      opacity: 0.9;
      margin-bottom: 5px;
    }}

    .header .date {{
      font-size: 16px;
      margin-top: 10px;
      opacity: 0.95;
    }}

    .stats {{
      background: rgba(255,255,255,0.1);
      padding: 15px;
      margin-top: 20px;
      border-radius: 8px;
      display: flex;
      justify-content: space-around;
      font-size: 14px;
    }}

    .stats div {{
      text-align: center;
    }}

    .stats .number {{
      font-size: 24px;
      font-weight: bold;
      display: block;
    }}

    .content {{
      padding: 30px;
    }}

    .category-section {{
      margin-bottom: 40px;
    }}

    .category-section:last-child {{
      margin-bottom: 0;
    }}

    .category-title {{
      font-size: 20px;
      font-weight: 600;
      color: {theme['primary']};
      margin-bottom: 20px;
      padding-bottom: 10px;
      border-bottom: 2px solid {theme['primary']};
    }}

    .article {{
      background: #f8f9fa;
      border-radius: 8px;
      padding: 20px;
      margin-bottom: 15px;
      transition: transform 0.2s, box-shadow 0.2s;
    }}

    .article:hover {{
      transform: translateY(-2px);
      box-shadow: 0 4px 12px rgba(0,0,0,0.1);
    }}

    .article-header {{
      display: flex;
      align-items: center;
      margin-bottom: 12px;
    }}

    .article-number {{
      background: {theme['primary']};
      color: white;
      width: 28px;
      height: 28px;
      border-radius: 50%;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      font-weight: bold;
      font-size: 14px;
      margin-right: 12px;
      flex-shrink: 0;
    }}

    .article-meta {{
      display: flex;
      gap: 15px;
      font-size: 13px;
      color: #666;
      flex-wrap: wrap;
    }}

    .source {{
      color: {theme['primary']};
      font-weight: 500;
    }}

    .time {{
      color: #999;
    }}

    .article-title {{
      font-size: 18px;
      margin-bottom: 10px;
      line-height: 1.4;
    }}

    .article-title a {{
      color: {theme['text']};
      text-decoration: none;
      transition: color 0.2s;
    }}

    .article-title a:hover {{
      color: {theme['primary']};
    }}

    .article-description {{
      color: #666;
      font-size: 14px;
      line-height: 1.6;
      margin-bottom: 12px;
    }}

    .article-footer {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      font-size: 12px;
      color: #999;
      margin-top: 12px;
      padding-top: 12px;
      border-top: 1px solid #e0e0e0;
      flex-wrap: wrap;
      gap: 10px;
    }}

    .keywords {{
      color: #666;
      font-size: 12px;
    }}

    .score {{
      background: {theme['accent']};
      color: white;
      padding: 3px 10px;
      border-radius: 12px;
      font-weight: 500;
    }}

    .footer {{
      background: #f8f9fa;
      padding: 30px;
      text-align: center;
      color: #666;
      font-size: 14px;
      border-top: 1px solid #e0e0e0;
    }}

    .footer p {{
      margin: 5px 0;
    }}

    .footer a {{
      color: {theme['primary']};
      text-decoration: none;
    }}

    @media (max-width: 600px) {{
      .header h1 {{
        font-size: 24px;
      }}

      .content {{
        padding: 20px;
      }}

      .article {{
        padding: 15px;
      }}

      .article-title {{
        font-size: 16px;
      }}

      .stats {{
        flex-direction: column;
        gap: 10px;
      }}
    }}
  </style>
</head>
<body>
  <div class="container">
    <div class="header">
      <h1>🍽️ {title}</h1>
      <div class="subtitle">每日精选酒店餐饮食物浪费领域最新动态</div>
      <div class="date">{today} {weekday}</div>
      <div class="stats">
        <div>
          <span class="number">{total_articles}</span>
          <span>篇新闻 Articles</span>
        </div>
        <div>
          <span class="number">{categories_count}</span>
          <span>个分类 Categories</span>
        </div>
      </div>
    </div>

    <div class="content">
      {sections_html}
    </div>

    <div class="footer">
      <p>📧 这是一份自动生成的新闻简报</p>
      <p>🔄 每天更新 | Daily Updates</p>
      <p style="margin-top: 15px; font-size: 12px; color: #999;">
        本简报由RSS聚合技术驱动，关注酒店餐饮食物浪费领域<br>
        Powered by RSS feeds | Focus on hotel & restaurant food waste
      </p>
    </div>
  </div>
</body>
</html>
"""
    return html


def save_newsletter(html, output_file='output/newsletter.html'):
    """Save newsletter HTML to file"""
    os.makedirs(os.path.dirname(output_file), exist_ok=True)

    # Also save with date in filename
    today = datetime.now().strftime('%Y-%m-%d')
    dated_file = f'output/newsletter-{today}.html'

    # Save both files
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(html)

    with open(dated_file, 'w', encoding='utf-8') as f:
        f.write(html)

    print(f"\n✅ Newsletter saved to:")
    print(f"   - {output_file}")
    print(f"   - {dated_file}")

    return output_file


def main():
    """Main execution function"""
    print("📰 Generating newsletter...\n")

    # Load config and articles
    config = load_config()
    articles = load_ranked_articles()

    if not articles:
        print("❌ No articles found! Please run fetch_news.py and rank_content.py first.")
        return None

    print(f"Generating newsletter with {len(articles)} articles...")

    # Generate HTML
    html = generate_newsletter_html(articles, config)

    # Save newsletter
    output_file = save_newsletter(html)

    # Print summary
    print(f"\n{'='*60}")
    print(f"Newsletter generated successfully!")
    print(f"{'='*60}")

    return output_file


if __name__ == '__main__':
    main()
