import gzip
import os
import re
from io import BytesIO
import xml.etree.ElementTree as ET
import requests

INPUT_M3U = "custom.m3u"

EPG_URLS = [
    "https://epgshare01.online/epgshare01/epg_ripper_IN1.xml.gz",
    "https://epgshare01.online/epgshare01/epg_ripper_IN2.xml.gz",
    "https://epgshare01.online/epgshare01/epg_ripper_IN4.xml.gz",
]

def get_m3u_tvg_ids(m3u_file):
    ids = set()
    if not os.path.exists(m3u_file):
        print(f"Error: {m3u_file} nahi mili!")
        return ids
    with open(m3u_file, "r", encoding="utf-8") as f:
        for line in f:
            match = re.search(r'tvg-id="([^"]+)"', line)
            if match and match.group(1).strip():
                ids.add(match.group(1).strip())
    return ids

def main():
    target_channels = get_m3u_tvg_ids(INPUT_M3U)
    if not target_channels:
        print("Koi valid tvg-id nahi mili. Script ruk rahi hai.")
        return

    print(f"custom.m3u se {len(target_channels)} unique tvg-ids mili hain.")

    master_tv = ET.Element("tv", {"generator-info-name": "settop-box-epg"})
    added_channels = set()
    prog_count = 0
    headers = {"User-Agent": "Mozilla/5.0"}

    for url in EPG_URLS:
        print(f"Downloading {url}...")
        try:
            response = requests.get(url, headers=headers, timeout=60)
            response.raise_for_status()

            with gzip.GzipFile(fileobj=BytesIO(response.content)) as gz:
                tree = ET.parse(gz)
                root = tree.getroot()

                for ch in root.findall("channel"):
                    ch_id = ch.get("id")
                    if ch_id in target_channels and ch_id not in added_channels:
                        master_tv.append(ch)
                        added_channels.add(ch_id)

                for prog in root.findall("programme"):
                    if prog.get("channel") in target_channels:
                        master_tv.append(prog)
                        prog_count += 1

        except Exception as e:
            print(f"Error processing {url}: {e}")

    output_tree = ET.ElementTree(master_tv)
    ET.indent(output_tree, space="  ", level=0)

    # 1. Plain epg.xml save karna
    output_tree.write("epg.xml", encoding="utf-8", xml_declaration=True)

    # 2. Compressed epg.xml.gz save karna (jo aapke M3U header mein hai)
    with gzip.open("epg.xml.gz", "wb") as f_gz:
        output_tree.write(f_gz, encoding="utf-8", xml_declaration=True)

    print(f"Done! {len(added_channels)} channels aur {prog_count} programmes save ho gaye.")

if __name__ == "__main__":
    main()
  
