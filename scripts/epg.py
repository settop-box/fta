import json
import urllib.request
import xml.etree.ElementTree as ET
import gzip
import io

def fetch_json(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=30) as res:
        return json.loads(res.read().decode('utf-8'))

print("EPG ban raha hai...")

guides = fetch_json("https://settop-box.github.io/api/guides.json")

# Sirf wo guides jinke paas url hai
guide_urls = []
for g in guides:
    sources = g.get('sources', [])
    for s in sources:
        url = s.get('url', '')
        if url and url not in guide_urls:
            guide_urls.append(url)

print(f"Total guides: {len(guide_urls)}")

root = ET.Element('tv')
seen_channels = set()
total_prog = 0

for idx, url in enumerate(guide_urls):
    try:
        print(f"{idx+1}/{len(guide_urls)} : {url[:80]}")
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=60) as res:
            data = res.read()
        # gzip ho to unzip karo
        if data[:2] == b'\x1f\x8b':
            data = gzip.decompress(data)
        if not data.strip():
            continue
        tv = ET.fromstring(data)
        for ch in tv.findall('channel'):
            cid = ch.get('id', '')
            if cid in seen_channels:
                continue
            seen_channels.add(cid)
            root.append(ch)
        for prog in tv.findall('programme'):
            root.append(prog)
            total_prog += 1
    except Exception as e:
        print(f"Skip: {e}")
        continue

tree = ET.ElementTree(root)
ET.indent(tree, space="  ")
tree.write('dist/epg.xml', encoding='utf-8', xml_declaration=True)

print(f"Done! Channels: {len(seen_channels)}, Programmes: {total_prog}")
