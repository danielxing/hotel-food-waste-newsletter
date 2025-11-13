#!/bin/bash

# Hotel Food Waste Newsletter - Local Runner
# This script runs the complete newsletter generation pipeline

echo "🍽️  Hotel Food Waste Newsletter Generator"
echo "=========================================="
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed"
    echo "Please install Python 3.8 or higher"
    exit 1
fi

# Check if dependencies are installed
echo "📦 Checking dependencies..."
if ! python3 -c "import feedparser" &> /dev/null; then
    echo "⚠️  Dependencies not found. Installing..."
    pip3 install -r requirements.txt
fi

echo "✅ Dependencies OK"
echo ""

# Step 1: Fetch news
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "📥 Step 1: Fetching news from RSS feeds..."
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
python3 fetch_news.py
if [ $? -ne 0 ]; then
    echo "❌ Failed to fetch news"
    exit 1
fi

echo ""

# Step 2: Rank content
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "📊 Step 2: Ranking and selecting articles..."
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
python3 rank_content.py
if [ $? -ne 0 ]; then
    echo "❌ Failed to rank content"
    exit 1
fi

echo ""

# Step 3: Generate newsletter
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "📰 Step 3: Generating newsletter HTML..."
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
python3 generate_newsletter.py
if [ $? -ne 0 ]; then
    echo "❌ Failed to generate newsletter"
    exit 1
fi

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "✅ Newsletter generated successfully!"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# Find the latest newsletter
LATEST_NEWSLETTER=$(ls -t output/newsletter-*.html 2>/dev/null | head -1)

if [ -n "$LATEST_NEWSLETTER" ]; then
    echo "📄 Newsletter saved to: $LATEST_NEWSLETTER"
    echo ""

    # Ask if user wants to open the newsletter
    read -p "Would you like to open the newsletter in your browser? (y/n) " -n 1 -r
    echo ""
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        open "$LATEST_NEWSLETTER" 2>/dev/null || xdg-open "$LATEST_NEWSLETTER" 2>/dev/null || echo "Please open $LATEST_NEWSLETTER manually"
    fi

    echo ""

    # Ask if user wants to send email
    read -p "Would you like to send this newsletter via email? (y/n) " -n 1 -r
    echo ""
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        echo ""
        echo "📧 Sending newsletter via email..."
        python3 send_email.py
    fi
fi

echo ""
echo "🎉 Done!"
