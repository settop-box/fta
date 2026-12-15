import gzip
from io import BytesIO
import xml.etree.ElementTree as ET
import requests

EPG_URLS = [
    "https://epgshare01.online/epgshare01/epg_ripper_IN1.xml.gz",
    "https://epgshare01.online/epgshare01/epg_ripper_IN2.xml.gz",
    "https://epgshare01.online/epgshare01/epg_ripper_IN4.xml.gz",
]

def main():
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

                # 1. Saare channels copy karna (duplicate IDs skip karke)
                for ch in root.findall("channel"):
                    ch_id = ch.get("id")
                    if ch_id and ch_id not in added_channels:
                        master_tv.append(ch)
                        added_channels.add(ch_id)

                # 2. Saare programmes copy karna
                for prog in root.findall("programme"):
                    master_tv.append(prog)
                    prog_count += 1

        except Exception as e:
            print(f"Error processing {url}: {e}")

    print(f"Total {len(added_channels)} channels aur {prog_count} programmes merge hue.")

    output_tree = ET.ElementTree(master_tv)
    ET.indent(output_tree, space="  ", level=0)

    # 1. Plain epg.xml save karna
    output_tree.write("epg.xml", encoding="utf-8", xml_declaration=True)

    # 2. Compressed epg.xml.gz save karna
    with gzip.open("epg.xml.gz", "wb") as f_gz:
        output_tree.write(f_gz, encoding="utf-8", xml_declaration=True)

    print("Done! epg.xml aur epg.xml.gz generate ho gayi hain.")

if __name__ == "__main__":
    main()

