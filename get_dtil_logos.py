import re
import requests

M3U_URL = ""https://iptv-org.github.io/iptv/countries/in.m3u"
CHANNELS_API_URL = ""https://iptv-org.github.io/api/channels.json"
EPG_URL = "https://epgshare01.online/epgshare01/epg_ripper_IN4.xml.gz"

# 1. IPTV-Org API से देश (Country) का डेटा लाना
api_response = requests.get(CHANNELS_API_URL)
channels_meta = {}
if api_response.status_code == 200:
  for ch in api_response.json():
    ch_id = ch.get("id", "")
    langs = ",".join(ch.get("languages", [])) if "languages" in ch else ""
    country = ch.get("country", "IN")
    channels_meta[ch_id] = {"language": langs, "country": country}

# 2. भारतीय M3U फाइल पढ़ना
m3u_response = requests.get(M3U_URL)
m3u_response.encoding = "utf-8"
lines = m3u_response.text.splitlines()

m3u_output = [f'#EXTM3U x-tvg-url="{EPG_URL}"']

i = 0
while i < len(lines):
  line = lines[i]
  # ठीक आपके भेजे गए लिंक (dtil.tmsimg.com/assets/) को मैच करना
  if line.startswith("#EXTINF:") and "dtil.tmsimg.com/assets/" in line:
    # 1. tvg-id
    tvg_id_match = re.search(r'tvg-id="([^"]*)"', line)
    tvg_id = tvg_id_match.group(1) if tvg_id_match else ""

    # 3. tvg-logo (?lock=720x540 हटाकर ओरिजिनल URL बनाना)
    logo_match = re.search(r'tvg-logo="([^"]*)"', line)
    raw_logo = logo_match.group(1) if logo_match else ""
    original_logo = re.sub(r"\?lock=[0-9x]+", "", raw_logo)

    # 6. group-title
    group_match = re.search(r'group-title="([^"]*)"', line)
    group_title = group_match.group(1) if group_match else "General"

    # 2. tvg-name (चैनल का साफ नाम)
    name_match = re.search(r",(.*)$", line)
    full_name = name_match.group(1).strip() if name_match else ""
    clean_name = re.sub(
        r"\s*\([0-9]+[pi]\)|\s*\[.*?\]", "", full_name
    ).strip()

    # API से country और language मैच करना
    base_id = tvg_id.split("@")[0]
    meta = channels_meta.get(base_id, {"country": "IN", "language": ""})
    tvg_country = meta["country"]
    tvg_language = meta["language"]

    # स्ट्रीम URL और एक्स्ट्रा VLC टैग्स निकालना
    extra_lines = []
    stream_url = ""
    j = i + 1
    while j < len(lines) and not lines[j].startswith("#EXTINF:"):
      if lines[j].startswith("#EXTVLCOPT:"):
        extra_lines.append(lines[j])
      elif lines[j].startswith("http"):
        stream_url = lines[j].strip()
        break
      j += 1

    # 1. tvg-id | 2. tvg-name | 3. tvg-logo | 4. tvg-country | 5. tvg-language | 6. group-title
    extinf_line = (
        f'#EXTINF:-1 tvg-id="{tvg_id}" tvg-name="{clean_name}" '
        f'tvg-logo="{original_logo}" tvg-country="{tvg_country}" '
        f'tvg-language="{tvg_language}" group-title="{group_title}",{full_name}'
    )

    m3u_output.append(extinf_line)
    m3u_output.extend(extra_lines)
    if stream_url:
      m3u_output.append(stream_url)

    i = j
    continue
  i += 1

# नई M3U फाइल सेव करना
with open("india_dtil.m3u", "w", encoding="utf-8") as f:
  f.write("\n".join(m3u_output) + "\n")

print(f"Success! Total {len(m3u_output)} lines saved in india_dtil.m3u")

