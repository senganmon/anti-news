import json
import random
import urllib.request
import urllib.parse
import xml.etree.ElementTree as ET
from datetime import datetime, timezone, timedelta

JST = timezone(timedelta(hours=9))

def fetch_rss(url, exclude_words):
    # 日本語を含むURLを安全な形式（パーセントエンコーディング）に変換
    parsed = urllib.parse.urlsplit(url)
    query = urllib.parse.quote(parsed.query, safe="=&+:?")
    safe_url = urllib.parse.urlunsplit((parsed.scheme, parsed.netloc, parsed.path, query, parsed.fragment))

    req = urllib.request.Request(safe_url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=15) as res:
        xml_data = res.read()
    root = ET.fromstring(xml_data)
    items = []
    for item in root.findall("./channel/item"):
        title = item.findtext("title", "").strip()
        link = item.findtext("link", "").strip()
        pub_date = item.findtext("pubDate", "").strip()
        source = item.findtext("source", "").strip()
        if not title or not link:
            continue
        if any(w in title for w in exclude_words):
            continue
        items.append({
            "title": title,
            "link": link,
            "pubDate": pub_date,
            "source": source
        })
    return items

def main():
    with open("sources.json", "r", encoding="utf-8") as f:
        config = json.load(f)

    exclude_words = config.get("exclude_words", [])
    genres = config.get("genres", [])
    random.shuffle(genres)

    picked = []
    for g in genres:
        if len(picked) >= 3:
            break
        try:
            items = fetch_rss(g["url"], exclude_words)
            if items:
                choice = random.choice(items[:10])
                picked.append({
                    "genre": g["name"],
                    "title": choice["title"],
                    "link": choice["link"],
                    "source": choice["source"]
                })
            else:
                print(f"No items found for {g['name']}")
        except Exception as e:
            print(f"Error fetching {g['name']}: {e}")

    output = {
        "updated_at": datetime.now(JST).strftime("%Y/%m/%d %H:%M"),
        "articles": picked
    }
    with open("today.json", "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)

if __name__ == "__main__":
    main()
