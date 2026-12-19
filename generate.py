import os
import re
import glob
import json
import urllib.request

def fetch_json(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req) as res:
        return json.loads(res.read().decode('utf-8'))

print("iptv-org API डेटा लोड हो रहा है...")
channels_data = fetch_json("https://settop-box.github.io/api/channels.json")
logos_data = fetch_json("https://settop-box.github.io/api/logos.json")
feeds_data = fetch_json("https://settop-box.github.io/api/feeds.json")
guides_data = fetch_json("https://settop-box.github.io/api/guides.json")

# तेज़ सर्च के लिए मैपिंग तैयार करें
channel_map = {ch['id']: ch for ch in channels_data}

logo_map = {}
for lg in logos_data:
    if lg['channel'] not in logo_map:
        logo_map[lg['channel']] = lg['url']

feed_lang_map = {}
for fd in feeds_data:
    key = f"{fd['channel']}@{fd['id']}"
    feed_lang_map[key] = ";".join(fd.get('languages', []))
    if fd['channel'] not in feed_lang_map:
        feed_lang_map[fd['channel']] = ";".join(fd.get('languages', []))

guide_map = {}
for gd in guides_data:
    sources = gd.get('sources', [])
    if sources and 'url' in sources[0]:
        guide_map[gd['channel']] = sources[0]['url']

# आउटपुट फ़ोल्डर्स बनाएं
os.makedirs("dist/countries", exist_ok=True)
os.makedirs("dist/categories", exist_ok=True)
os.makedirs("dist/languages", exist_ok=True)

all_entries = []
country_entries = {}
category_entries = {}
language_entries = {}
epg_urls = set()

# streams/ फ़ोल्डर की सभी .m3u फ़ाइलें पढ़ें
for filepath in sorted(glob.glob("streams/*.m3u")):
    with open(filepath, "r", encoding="utf-8") as f:
        lines = [line.strip() for line in f if line.strip()]

    i = 0
    while i < len(lines):
        if lines[i].startswith("#EXTINF"):
            extinf = lines[i]
            stream_url = lines[i+1] if (i + 1 < len(lines)) else ""
            i += 2

            id_match = re.search(r'tvg-id="([^"]+)"', extinf)
            name = extinf.split(",")[-1].strip()

            if id_match:
                raw_id = id_match.group(1)
                clean_id = raw_id.split("@")[0]

                ch_info = channel_map.get(clean_id, {})
                logo = logo_map.get(clean_id, "")
                country = ch_info.get("country", "")
                langs = feed_lang_map.get(raw_id) or feed_lang_map.get(clean_id, "")
                cats = ch_info.get("categories", [])
                group = cats[0].capitalize() if cats else "Undefined"

                if clean_id in guide_map:
                    epg_urls.add(guide_map[clean_id])

                formatted_entry = (
                    f'#EXTINF:-1 tvg-id="{raw_id}" '
                    f'tvg-name="{name}" '
                    f'tvg-logo="{logo}" '
                    f'tvg-country="{country}" '
                    f'tvg-language="{langs}" '
                    f'group-title="{group}",{name}\n'
                    f'{stream_url}\n'
                )

                all_entries.append(formatted_entry)

                # देश, कैटेगरी और भाषा के हिसाब से बांटें
                if country:
                    country_entries.setdefault(country.lower(), []).append(formatted_entry)
                for cat in (cats if cats else ["undefined"]):
                    category_entries.setdefault(cat.lower(), []).append(formatted_entry)
                for lng in (langs.split(";") if langs else []):
                    if lng:
                        language_entries.setdefault(lng.lower(), []).append(formatted_entry)
        else:
            i += 1

# हेडर (x-tvg-url के साथ)
epg_header = f'#EXTM3U x-tvg-url="{",".join(sorted(epg_urls))}"\n' if epg_urls else "#EXTM3U\n"

def write_playlist(path, entries):
    with open(path, "w", encoding="utf-8") as f:
        f.write(epg_header)
        f.writelines(entries)

# सभी फ़ाइलें सेव करें
write_playlist("dist/index.m3u", all_entries)
for code, items in country_entries.items():
    write_playlist(f"dist/countries/{code}.m3u", items)
for cat, items in category_entries.items():
    write_playlist(f"dist/categories/{cat}.m3u", items)
for lng, items in language_entries.items():
    write_playlist(f"dist/languages/{lng}.m3u", items)

print("सभी प्लेलिस्ट और फ़ोल्डर्स तैयार हो गए!")
