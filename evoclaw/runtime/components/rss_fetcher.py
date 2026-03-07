"""
RSS Source for EvoClaw - Fetches and processes RSS feeds
"""
import feedparser
import json
from datetime import datetime
from pathlib import Path

CONFIG_PATH = Path("/home/bro/.openclaw/workspace-cheer/evoclaw/config.json")
STATE_PATH = Path("/home/bro/.openclaw/workspace-cheer/memory/evoclaw-state.json")
EXPERIENCES_PATH = Path("/home/bro/.openclaw/workspace-cheer/memory/experiences")

def load_config():
    with open(CONFIG_PATH) as f:
        return json.load(f)

def load_state():
    if STATE_PATH.exists():
        with open(STATE_PATH) as f:
            return json.load(f)
    return {"rss_last_fetched": {}, "source_last_polled": {}}

def save_state(state):
    STATE_PATH.write_text(json.dumps(state, indent=2))

def fetch_feed(url):
    """Fetch a single RSS feed"""
    try:
        feed = feedparser.parse(url)
        entries = []
        for entry in feed.entries[:10]:  # Top 10 items
            entries.append({
                "title": entry.get("title", ""),
                "link": entry.get("link", ""),
                "summary": entry.get("summary", "")[:500],
                "published": entry.get("published", "")
            })
        return entries
    except Exception as e:
        print(f"Error fetching {url}: {e}")
        return []

def poll_rss_sources():
    """Main function to poll all RSS sources"""
    config = load_config()
    state = load_state()
    
    rss_config = config.get("sources", {}).get("rss", {})
    if not rss_config.get("enabled", False):
        return []
    
    feeds = rss_config.get("feeds", [])
    all_entries = []
    
    for feed_url in feeds:
        entries = fetch_feed(feed_url)
        for entry in entries:
            entry["source"] = feed_url
            entry["fetched_at"] = datetime.now().isoformat()
            all_entries.append(entry)
    
    # Log as experiences
    date_str = datetime.now().strftime("%Y-%m-%d")
    exp_file = EXPERIENCES_PATH / f"{date_str}.jsonl"
    EXPERIENCES_PATH.mkdir(parents=True, exist_ok=True)
    
    for entry in all_entries:
        exp_record = {
            "timestamp": entry["fetched_at"],
            "type": "rss",
            "significance": "routine",
            "source": entry["source"],
            "title": entry["title"],
            "summary": entry["summary"],
            "link": entry["link"]
        }
        with open(exp_file, "a") as f:
            f.write(json.dumps(exp_record, ensure_ascii=False) + "\n")
    
    # Update state
    state["rss_last_fetched"] = datetime.now().isoformat()
    save_state(state)
    
    print(f"Fetched {len(all_entries)} RSS entries from {len(feeds)} feeds")
    return all_entries

if __name__ == "__main__":
    poll_rss_sources()
