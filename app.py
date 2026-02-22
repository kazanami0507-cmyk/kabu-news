import streamlit as st
import feedparser
from datetime import datetime
import urllib.parse

# Set page config for a better look
st.set_page_config(
    page_title="Stock News Collector (RSS)",
    page_icon="📰",
    layout="wide"
)

# Custom CSS for card styling
st.markdown("""
<style>
    .news-card {
        padding: 15px;
        border-radius: 8px;
        border: 1px solid #eee;
        margin-bottom: 15px;
        background-color: #ffffff;
        box-shadow: 0 2px 4px rgba(0,0,0,0.05);
    }
    .news-source {
        font-size: 0.8rem;
        font-weight: bold;
        color: #e67e22;
        margin-bottom: 5px;
    }
    .news-title {
        font-size: 1.05rem;
        font-weight: bold;
        color: #2c3e50;
        margin-bottom: 10px;
        line-height: 1.4;
    }
    .news-url a {
        font-size: 0.9rem;
        color: #3498db;
        text-decoration: none;
    }
    .news-url a:hover {
        text-decoration: underline;
    }
</style>
""", unsafe_allow_html=True)

def get_stock_news_rss(keyword):
    # Google News RSS URL
    encoded_keyword = urllib.parse.quote(keyword)
    rss_url = f"https://news.google.com/rss/search?q={encoded_keyword}&hl=ja&gl=JP&ceid=JP:ja"
    
    try:
        feed = feedparser.parse(rss_url)
        news_items = []
        
        for entry in feed.entries:
            title = entry.title
            link = entry.link
            
            # Google News RSS titles usually end with " - Media Name"
            # We can extract the media name from the source tag if available, 
            # or parse it from the title.
            source = "不明"
            if hasattr(entry, 'source'):
                source = entry.source.get('title', '不明')
            elif " - " in title:
                parts = title.rsplit(" - ", 1)
                title = parts[0]
                source = parts[1]
            
            news_items.append({
                "title": title,
                "link": link,
                "source": source,
                "published": entry.published if hasattr(entry, 'published') else ""
            })
            
        return news_items
            
    except Exception as e:
        st.error(f"Error fetching news for {keyword}: {e}")
        return []

# App Headers
st.title("📰 銘柄別 ニュースアグリゲーター (Googleニュース RSS)")
st.write("Googleニュースから最新情報を一括取得します。多様なメディアの情報を確認できます。")

# Stocks to monitor
stocks = {
    "4582": "シンバイオ製薬",
    "3350": "メタプラネット"
}

# Sidebar for controls
with st.sidebar:
    st.header("設定")
    if st.button("ニュースを更新"):
        st.rerun()

# Main content
cols = st.columns(len(stocks))

for i, (code, name) in enumerate(stocks.items()):
    with cols[i]:
        st.subheader(f"{name} ({code})")
        
        # Use a container with a fixed height to make it scrollable
        with st.container(height=700):
            news = get_stock_news_rss(name)
            
            if news:
                for item in news:
                    st.markdown(f"""
                    <div class="news-card">
                        <div class="news-source">📍 {item['source']}</div>
                        <div class="news-title">{item['title']}</div>
                        <div class="news-url"><a href="{item['link']}" target="_blank">記事を詳しく読む 🔗</a></div>
                    </div>
                    """, unsafe_allow_html=True)
            else:
                st.info("現在、関連するニュースは見つかりませんでした。")

st.divider()
st.caption("Powered by Streamlit & Google News RSS")
