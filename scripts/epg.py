import gzip
from io import BytesIO
import xml.etree.ElementTree as ET
import requests

# URL ko 2 parts mein joda hai taaki copy-paste mein bilkul na toote
EPG_URL = "https://epgshare01.online" + "/epgshare01/epg_ripper_IN4.xml.gz"

TARGET_CHANNELS = {
    "AAJ.TAK.in",
    "INDIA.TODAY.in",
}

def main():
    master_tv = ET.Element("tv", {"generator-info-name": "settop-box-epg"})
    added_channels = set()
    prog_count = 0
    headers = {"User-Agent": "Mozilla/5.0"}

    print(f"Downloading {EPG_URL}...")
    response = requests.get(EPG_URL, headers=headers, timeout=60)
    response.raise_for_status()

    with gzip.GzipFile(fileobj=BytesIO(response.content)) as gz:
        tree = ET.parse(gz)
        root = tree.getroot()

        for ch in root.findall("channel"):
            ch_id = ch.get("id")
            if ch_id in TARGET_CHANNELS and ch_id not in added_channels:
                master_tv.append(ch)
                added_channels.add(ch_id)

        for prog in root.findall("programme"):
            if prog.get("channel") in TARGET_CHANNELS:
                master_tv.append(prog)
                prog_count += 1

    print(f"Done! {len(added_channels)} channels aur {prog_count} programmes save hue.")

    output_tree = ET.ElementTree(master_tv)
    ET.indent(output_tree, space="  ", level=0)

    # 1. Plain epg.xml save karna
    output_tree.write("epg.xml", encoding="utf-8", xml_declaration=True)

    # 2. Compressed epg.xml.gz save karna
    with gzip.open("epg.xml.gz", "wb") as f_gz:
        output_tree.write(f_gz, encoding="utf-8", xml_declaration=True)

if __name__ == "__main__":
    main()
    
