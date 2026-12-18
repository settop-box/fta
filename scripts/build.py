import os
import re
import requests
from concurrent.futures import ThreadPoolExecutor

# Configuration
SOURCE_M3U = "https://github.io"
WHITELIST_FILE = "config/fta_whitelist.txt"
OUTPUT_DIR = "public"
README_FILE = "README.md"
BASE_URL = "https://github.io"

def load_whitelist():
    if not os.path.exists(WHITELIST_FILE):
        return []
    with open(WHITELIST_FILE, "r", encoding="utf-8") as f:
        return [line.strip().lower() for line in f if line.strip() and not line.startswith("#")]

def check_stream(channel):
    url = channel["url"]
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
    try:
        r = requests.get(url, headers=headers, timeout=6, stream=True)
        if r.status_code == 200:
            return channel
    except Exception:
        pass
    return None

def parse_and_filter_m3u(whitelist):
    print("Fetching upstream iptv-org playlist...")
    resp = requests.get(SOURCE_M3U, timeout=15)
    lines = resp.text.splitlines()
    
    channels = []
    for i in range(len(lines)):
        if lines[i].startswith("#EXTINF:"):
            extinf = lines[i]
            url = lines[i + 1].strip() if i + 1 < len(lines) else ""
            if not url or url.startswith("#"):
                continue
            
            # Match against whitelist
            extinf_lower = extinf.lower()
            if any(w in extinf_lower for w in whitelist):
                tvg_id = re.search(r'tvg-id="([^"]*)"', extinf)
                group = re.search(r'group-title="([^"]*)"', extinf)
                name = extinf.split(",")[-1].strip()
                
                cid = tvg_id.group(1) if tvg_id else ""
                country = cid.split(".")[-1].lower() if "." in cid else "int"
                category = group.group(1).split(";")[0].strip().lower() if group else "general"
                category = re.sub(r'[^a-z0-9]', '', category) or "general"

                channels.append({
                    "extinf": extinf,
                    "url": url,
                    "name": name,
                    "country": country,
                    "category": category
                })
    return channels

def write_m3u(filepath, items):
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with open(filepath, "w", encoding="utf-8") as f:
        f.write('#EXTM3U x-tvg-url="https://github.io"\n')
        for item in items:
            f.write(f"{item['extinf']}\n{item['url']}\n")

def update_readme(total, countries, categories):
    if not os.path.exists(README_FILE):
        return
    with open(README_FILE, "r", encoding="utf-8") as f:
        content = f.read()

    # Update total badge
    content = re.sub(r'Active_FTA_Channels-\d+-brightgreen', f'Active_FTA_Channels-{total}-brightgreen', content)

    # Build Category Table
    cat_rows = ["| Category | Channels | Playlist |", "| :--- | :---: | :--- |"]
    for cat, items in sorted(categories.items()):
        cat_rows.append(f"| {cat.capitalize()} | {len(items)} | `{BASE_URL}/categories/{cat}.m3u` |")
    
    # Build Country Table
    country_rows = ["| Country | Channels | Playlist |", "| :--- | :---: | :--- |"]
    for code, items in sorted(countries.items()):
        country_rows.append(f"| {code.upper()} | {len(items)} | `{BASE_URL}/countries/{code}.m3u` |")

    content = re.sub(r'<!-- CATEGORIES_START -->.*?<!-- CATEGORIES_END -->', 
                     f"<!-- CATEGORIES_START -->\n" + "\n".join(cat_rows) + "\n<!-- CATEGORIES_END -->", 
                     content, flags=re.DOTALL)
    
    content = re.sub(r'<!-- COUNTRIES_START -->.*?<!-- COUNTRIES_END -->', 
                     f"<!-- COUNTRIES_START -->\n" + "\n".join(country_rows) + "\n<!-- COUNTRIES_END -->", 
                     content, flags=re.DOTALL)

    with open(README_FILE, "w", encoding="utf-8") as f:
        f.write(content)

def main():
    whitelist = load_whitelist()
    candidates = parse_and_filter_m3u(whitelist)
    print(f"Found {len(candidates)} FTA candidates. Checking active status...")

    with ThreadPoolExecutor(max_workers=20) as executor:
        results = list(executor.map(check_stream, candidates))
    
    active_channels = [r for r in results if r is not None]
    print(f"Active FTA channels verified: {len(active_channels)}")

    # Sort alphabetically by name
    active_channels.sort(key=lambda x: x["name"].lower())

    # Write Master Playlist
    write_m3u(f"{OUTPUT_DIR}/index.m3u", active_channels)

    # Group by Country & Category
    countries = {}
    categories = {}
    for ch in active_channels:
        countries.setdefault(ch["country"], []).append(ch)
        categories.setdefault(ch["category"], []).append(ch)

    for code, items in countries.items():
        write_m3u(f"{OUTPUT_DIR}/countries/{code}.m3u", items)

    for cat, items in categories.items():
        write_m3u(f"{OUTPUT_DIR}/categories/{cat}.m3u", items)

    update_readme(len(active_channels), countries, categories)
    print("Build completed successfully!")

if __name__ == "__main__":
    main()
              
