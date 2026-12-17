import csv
import json
import re
import requests

SOURCE_URL = "https://iptv-org.github.io/iptv/index.countries.m3u"

response = requests.get(SOURCE_URL)
response.encoding = "utf-8"
lines = response.text.splitlines()

dtil_channels = []

for line in lines:
  # केवल उन्हीं लाइनों को चुनना जिनमें dtil.tmsimg.com का लिंक है
  if line.startswith("#EXTINF:") and "dtil.tmsimg.com/assets/" in line:
    # tvg-id निकालना
    tvg_id_match = re.search(r'tvg-id="([^"]*)"', line)
    tvg_id = tvg_id_match.group(1) if tvg_id_match else ""

    # tvg-logo निकालना और ?lock=720x540 हटाकर ओरिजिनल URL बनाना
    logo_match = re.search(r'tvg-logo="([^"]*)"', line)
    raw_logo = logo_match.group(1) if logo_match else ""
    original_logo = re.sub(r"\?lock=[0-9x]+", "", raw_logo)

    # चैनल का साफ नाम (tvg-name) निकालना
    name_match = re.search(r",(.*)$", line)
    full_name = name_match.group(1).strip() if name_match else ""
    clean_name = re.sub(
        r"\s*\([0-9]+[pi]\)|\s*\[.*?\]", "", full_name
    ).strip()

    dtil_channels.append({
        "tvg_name": clean_name,
        "tvg_id": tvg_id,
        "original_logo_url": original_logo,
    })

# 1. Excel / CSV फाइल में सेव करना
with open("india_dtil_logos.csv", "w", newline="", encoding="utf-8") as f:
  writer = csv.DictWriter(
      f, fieldnames=["tvg_name", "tvg_id", "original_logo_url"]
  )
  writer.writeheader()
  writer.writerows(dtil_channels)

# 2. JSON फाइल में सेव करना
with open("india_dtil_logos.json", "w", encoding="utf-8") as f:
  json.dump(dtil_channels, f, indent=2, ensure_ascii=False)

print(f"Total {len(dtil_channels)} dtil.tmsimg.com Indian logos extracted!")

