import gzip
import re
from datetime import datetime, timedelta
import xml.etree.ElementTree as ET
from bs4 import BeautifulSoup
import requests

URL = "https://intvschedule.com/channel/aaj-tak/"
CHANNEL_ID = "AajTak.in"
CHANNEL_NAME = "Aaj Tak"

def fetch_and_generate():
  # असली ब्राउज़र जैसा हेडर ताकि वेबसाइट ब्लॉक न करे
  headers = {
      "User-Agent": (
          "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
          " (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
      ),
      "Accept-Language": "en-US,en;q=0.9",
  }

  response = requests.get(URL, headers=headers, timeout=15)
  response.raise_for_status()  # अगर साइट ब्लॉक करे तो साफ एरर दिखाएगा
  soup = BeautifulSoup(response.text, "html.parser")

  tv = ET.Element("tv", {"generator-info-name": "CustomEPG"})
  channel = ET.SubElement(tv, "channel", {"id": CHANNEL_ID})
  ET.SubElement(channel, "display-name").text = CHANNEL_NAME

  # IST (भारतीय समय) के हिसाब से आज की तारीख
  ist_now = datetime.utcnow() + timedelta(hours=5, minutes=30)
  today_str = ist_now.strftime("%Y%m%d")

  headings = soup.find_all("h3")
  count = 0

  for h3 in headings:
    title = h3.get_text(strip=True)
    if title in ["Explore", "Legal", "Frequently Asked Questions", "Aaj Tak"]:
      continue

    parent = h3.find_parent()
    if not parent:
      continue

    text_block = parent.get_text(" ", strip=True)
    time_match = re.search(
        r"(\d{1,2}:\d{2}\s*[AP]M)\s*-\s*(\d{1,2}:\d{2}\s*[AP]M)",
        text_block,
        re.IGNORECASE,
    )

    if time_match:
      start_str, stop_str = time_match.groups()
      start_dt = datetime.strptime(
          f"{today_str} {start_str.replace(' ', '').upper()}", "%Y%m%d%I:%M%p"
      )
      stop_dt = datetime.strptime(
          f"{today_str} {stop_str.replace(' ', '').upper()}", "%Y%m%d%I:%M%p"
      )

      if stop_dt <= start_dt:
        stop_dt += timedelta(days=1)

      start_xml = start_dt.strftime("%Y%m%d%H%M%S +0530")
      stop_xml = stop_dt.strftime("%Y%m%d%H%M%S +0530")

      desc_p = parent.find("p")
      desc = desc_p.get_text(strip=True) if desc_p else title

      prog = ET.SubElement(
          tv,
          "programme",
          {"start": start_xml, "stop": stop_xml, "channel": CHANNEL_ID},
      )
      ET.SubElement(prog, "title", {"lang": "en"}).text = title
      ET.SubElement(prog, "desc", {"lang": "en"}).text = desc
      count += 1

  print(f"Total programs added: {count}")

  tree = ET.ElementTree(tv)
  ET.indent(tree, space="  ", level=0)
  tree.write("epg.xml", encoding="utf-8", xml_declaration=True)

  with open("epg.xml", "rb") as f_in:
    with gzip.open("epg.xml.gz", "wb") as f_out:
      f_out.writelines(f_in)

if __name__ == "__main__":
  fetch_and_generate()

