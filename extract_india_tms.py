import csv
import json
import re
import requests

# आपका भारतीय चैनलों का लाइव लिंक
SOURCE_URL = "https://iptv-org.github.io/iptv/countries/in.m3u"

response = requests.get(SOURCE_URL)
response.encoding = "utf-8"
lines = response.text.splitlines()

channels = []

for line in lines:
  if line.startswith("#EXTINF:") and "https://tmsimg.com" in line:
    # tvg-id निकालना
    tvg_id_match = re.search(r'tvg-id="([^"]*)"', line)
    tvg_id = tvg_id_match.group(1) if tvg_id_match else ""

    # tvg-logo निकालना और ?lock=720x540 हटाकर ओरिजिनल URL बनाना
    logo_match = re.search(r'tvg-logo="([^"]*)"', line)
    raw_logo = logo_match.group(1) if logo_match else ""
    original_logo = re.sub(r"\?lock=[0-9x]+", "", raw_logo)

    # चैनल का नाम निकालना (जैसे "DD Bangla (576p)" से "DD Bangla")
    name_match = re.search(r",(.*)$", line)
    full_name = name_match.group(1).strip() if name_match else ""
    clean_name = re.sub(
        r"\s*\([0-9]+p\)|\s*\[.*?\]", "", full_name
    ).strip()

    channels.append({
        "tvg_id": tvg_id,
        "tvg_name": clean_name,
        "full_title": full_name,
        "original_logo_url": original_logo,
    })

# 1. CSV (Excel) फाइल में सेव करना
with open("india_tms_logos.csv", "w", newline="", encoding="utf-8") as f:
  writer = csv.DictWriter(
      f, fieldnames=["tvg_id", "tvg_name", "full_title", "original_logo_url"]
  )
  writer.writeheader()
  writer.writerows(channels)

# 2. JSON फाइल में सेव करना
with open("india_tms_logos.json", "w", encoding="utf-8") as f:
  json.dump(channels, f, indent=2, ensure_ascii=False)

print(f"Total {len(channels)} Indian TMS logos extracted successfully!")
