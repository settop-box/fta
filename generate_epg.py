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
  headers = {"User-Agent": "Mozilla/5.0"}
  response = requests.get(URL, headers=headers)
  soup = BeautifulSoup(response.text, "html.parser")

  # XMLTV रूट एलिमेंट बनाएं
  tv = ET.Element("tv", {"generator-info-name": "CustomEPG"})

  # चैनल की जानकारी जोड़ें
  channel = ET.SubElement(tv, "channel", {"id": CHANNEL_ID})
  ET.SubElement(channel, "display-name").text = CHANNEL_NAME

  # आज की तारीख (IST)
  today_str = datetime.now().strftime("%Y%m%d")

  # पेज से प्रोग्राम्स पार्स करें (वेबसाइट के HTML स्ट्रक्चर के अनुसार)
  # नोट: यदि साइट का HTML स्ट्रक्चर बदलता है, तो नीचे दिए गए सेलेक्टर्स को अपडेट करना होगा
  headings = soup.find_all("h3")

  for h3 in headings:
    title = h3.get_text(strip=True)
    # अनावश्यक हेडिंग्स को छोड़ें
    if title in ["Explore", "Legal", "Frequently Asked Questions"]:
      continue

    parent = h3.find_parent()
    if not parent:
      continue

    text_block = parent.get_text(" ", strip=True)
    # समय का पैटर्न ढूंढें (जैसे: 06:00 PM - 07:00 PM)
    time_match = re.search(
        r"(\d{2}:\d{2}\s*[AP]M)\s*-\s*(\d{2}:\d{2}\s*[AP]M)", text_block
    )

    if time_match:
      start_str, stop_str = time_match.groups()

      # 24-घंटे के फॉर्मेट में बदलें
      start_dt = datetime.strptime(
          f"{today_str} {start_str.replace(' ', '')}", "%Y%m%d%I:%M%p"
      )
      stop_dt = datetime.strptime(
          f"{today_str} {stop_str.replace(' ', '')}", "%Y%m%d%I:%M%p"
      )

      # अगर शो रात 12 बजे के बाद खत्म होता है
      if stop_dt <= start_dt:
        stop_dt += timedelta(days=1)

      start_xml = start_dt.strftime("%Y%m%d%H%M%S +0530")
      stop_xml = stop_dt.strftime("%Y%m%d%H%M%S +0530")

      # डिस्क्रिप्शन निकालें
      desc_p = parent.find("p")
      desc = desc_p.get_text(strip=True) if desc_p else title

      # प्रोग्राम टैग जोड़ें
      prog = ET.SubElement(
          tv,
          "programme",
          {"start": start_xml, "stop": stop_xml, "channel": CHANNEL_ID},
      )
      ET.SubElement(prog, "title", {"lang": "en"}).text = title
      ET.SubElement(prog, "desc", {"lang": "en"}).text = desc

  # epg.xml सेव करें
  tree = ET.ElementTree(tv)
  ET.indent(tree, space="  ", level=0)
  tree.write("epg.xml", encoding="utf-8", xml_declaration=True)

  # epg.xml.gz (कंप्रेस्ड फ़ाइल) सेव करें
  with open("epg.xml", "rb") as f_in:
    with gzip.open("epg.xml.gz", "wb") as f_out:
      f_out.writelines(f_in)

  print("EPG files generated successfully!")


if __name__ == "__main__":
  fetch_and_generate()
