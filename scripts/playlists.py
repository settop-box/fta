import re, os, html
from collections import defaultdict

SRC = "streams/index.m3u"
OUT = ".gh-pages"
os.makedirs(f"{OUT}/categories", exist_ok=True)
os.makedirs(f"{OUT}/languages", exist_ok=True)
os.makedirs(f"{OUT}/countries", exist_ok=True)

with open(SRC, encoding="utf-8", errors="ignore") as f:
    lines = f.read().splitlines()

# #EXTINF + URL ka joda banao
entries = []
for i in range(len(lines)):
    if lines[i].startswith("#EXTINF"):
        if i + 1 < len(lines) and lines[i+1].startswith("http"):
            entries.append((lines[i], lines[i+1]))

def get_attr(extinf, key):
    m = re.search(rf'{key}="([^"]*)"', extinf)
    return m.group(1) if m else ""

def slug(s):
    return re.sub(r'[^A-Za-z0-9]+', '-', s.strip().lower()).strip('-') or "unknown"

cats = defaultdict(list)
langs = defaultdict(list)
countrys = defaultdict(list)

for extinf, url in entries:
    cat = get_attr(extinf, "group-title") or "Other"
    lang = get_attr(extinf, "tvg-language") or "Unknown"
    country = get_attr(extinf, "tvg-country") or "Unknown"
    cats[cat].append((extinf, url))
    langs[lang].append((extinf, url))
    countrys[country].append((extinf, url))

def write_m3u(path, items, x_tvg="https://settop-box.github.io/fta/epg.xml"):
    with open(path, "w", encoding="utf-8") as f:
        f.write(f'#EXTM3U x-tvg-url="{x_tvg}"\n')
        for extinf, url in items:
            f.write(extinf + "\n" + url + "\n")

# Main files
write_m3u(f"{OUT}/index.m3u", entries)

# Category index + alag-alag
with open(f"{OUT}/index.category.m3u", "w", encoding="utf-8") as f:
    f.write('#EXTM3U x-tvg-url="https://settop-box.github.io/fta/epg.xml"\n')
    for cat, items in sorted(cats.items()):
        fn = f"categories/{slug(cat)}.m3u"
        write_m3u(f"{OUT}/{fn}", items)
        f.write(f'#EXTINF:-1 group-title="{cat}",{cat}\nhttps://settop-box.github.io/fta/{fn}\n')

with open(f"{OUT}/index.language.m3u", "w", encoding="utf-8") as f:
    f.write('#EXTM3U x-tvg-url="https://settop-box.github.io/fta/epg.xml"\n')
    for lang, items in sorted(langs.items()):
        fn = f"languages/{slug(lang)}.m3u"
        write_m3u(f"{OUT}/{fn}", items)
        f.write(f'#EXTINF:-1 group-title="{lang}",{lang}\nhttps://settop-box.github.io/fta/{fn}\n')

with open(f"{OUT}/index.country.m3u", "w", encoding="utf-8") as f:
    f.write('#EXTM3U x-tvg-url="https://settop-box.github.io/fta/epg.xml"\n')
    for country, items in sorted(countrys.items()):
        fn = f"countries/{slug(country)}.m3u"
        write_m3u(f"{OUT}/{fn}", items)
        f.write(f'#EXTINF:-1 group-title="{country}",{country}\nhttps://settop-box.github.io/fta/{fn}\n')

# index.html - chota sa
with open(f"{OUT}/index.html", "w", encoding="utf-8") as f:
    f.write("""<h1>FTA Playlist</h1><ul>
<li><a href="index.m3u">index.m3u</a></li>
<li><a href="index.category.m3u">index.category.m3u</a></li>
<li><a href="index.language.m3u">index.language.m3u</a></li>
<li><a href="index.country.m3u">index.country.m3u</a></li>
<li><a href="epg.xml">epg.xml</a></li>
<li><a href="epg.xml.gz">epg.xml.gz</a></li>
</ul>""")

print(f"Ho gaya: {len(entries)} channels, {len(cats)} categories, {len(langs)} languages, {len(countrys)} countries")
