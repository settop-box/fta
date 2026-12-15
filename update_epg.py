import gzip
from io import BytesIO
import xml.etree.ElementTree as ET
import requests

# 1. EPGShare01 ke links
EPG_URLS = [
    "https://epgshare01.online/epgshare01/epg_ripper_IN1.xml.gz",
    "https://epgshare01.online/epgshare01/epg_ripper_IN2.xml.gz",
    "https://epgshare01.online/epgshare01/epg_ripper_IN4.xml.gz",
]

# 2. Sirf wahi channels jo aapko chahiye (Aap aur bhi IDs yahan add kar sakte hain)
TARGET_CHANNELS = {
    "SET.in",
    "SET.HD.in",
    # Example ke liye agar aur chahiye toh neeche wali lines se '#' hata dein:
    # "Sony.SAB.in",
    # "Sony.SAB.HD.in",
    # "Star.Plus.in",
    # "Zee.TV.in",
    # "Colors.in",
    # "Aaj.Tak.in",
}

# Master XMLTV structure banayein
master_tv = ET.Element("tv", {"generator-info-name": "Custom-EPGShare-Filter"})
added_channels = set()

headers = {"User-Agent": "Mozilla/5.0"}

for url in EPG_URLS:
  print(f"Downloading {url}...")
  try:
    response = requests.get(url, headers=headers, timeout=60)
    response.raise_for_status()

    # .gz file ko memory mein decompress karein
    with gzip.GzipFile(fileobj=BytesIO(response.content)) as gz:
      tree = ET.parse(gz)
      root = tree.getroot()

      # 1. Channels filter karein
      for ch in root.findall("channel"):
        ch_id = ch.get("id")
        if ch_id in TARGET_CHANNELS and ch_id not in added_channels:
          master_tv.append(ch)
          added_channels.add(ch_id)

      # 2. Sirf unhi channels ke programmes copy karein
      for prog in root.findall("programme"):
        if prog.get("channel") in TARGET_CHANNELS:
          master_tv.append(prog)

  except Exception as e:
    print(f"Error processing {url}: {e}")

# Final epg.xml save karein
output_tree = ET.ElementTree(master_tv)
ET.indent(output_tree, space="  ", level=0)
output_tree.write("epg.xml", encoding="utf-8", xml_declaration=True)
print(f"Done! Total {len(added_channels)} channels saved to epg.xml.")
