import gzip
import re
from datetime import datetime, timedelta
import xml.etree.ElementTree as ET
from bs4 import BeautifulSoup
import requests

# ध्यान दें: पूरा URL होना ज़रूरी है
URL = "https://intvschedule.com/channel/aaj-tak/"
CHANNEL_ID = "AajTak.in"
CHANNEL_NAME = "Aaj Tak"

def fetch_and_generate():
  headers = {
      "User-Agent": (
          "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
          " (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
      ),
      "Accept-Language": "en-US,en;q=0.9",
  }

  response = requests.get(URL, headers=headers, timeout=15)
  response.raise_for_status()
  soup = BeautifulSoup(response.text, "html.parser")

  tv = ET.Element("tv", {"generator-info-name": "CustomEPG"})
  channel = ET.SubElement(tv, "channel", {"id": CHANNEL_ID})
  ET.SubElement(channel, "display-name").text = CHANNEL_NAME

  # भारतीय समय (IST) के हिसाब से आज की तारीख
  ist_now = datetime.utcnow() + timedelta(hours=5, minutes=30)
  today_str = ist_now.strftime("%Y%m%d")

  # पूरे पेज का टेक्स्ट एक साथ जोड़ें ताकि टूटी हुई समय की लाइनें जुड़ जाएं
  full_text = soup.get_text("\n")
  # "12:00 AM -\n12:10 AM" को एक लाइन "12:00 AM - 12:10 AM" में बदलें
  clean_text = re.sub(
      r"(\d{1,2}:\d{2}\s*[AP]M)\s*-\s*\n+\s*(\d{1,2}:\d{2}\s*[AP]M)",
      r"\1 - \2",
      full_text,
      flags=re.IGNORECASE,
  )

  lines = [line.strip() for line in clean_text.split("\n") if line.strip()]
  time_pattern = re.compile(
      r"^(\d{1,2}:\d{2}\s*[AP]M)\s*-\s*(\d{1,2}:\d{2}\s*[AP]M)$", re.IGNORECASE
  )

  count = 0
  for i, line in enumerate(lines):
    match = time_pattern.match(line)
    if match:
      start_str, stop_str = match.groups()

      # समय के ठीक अगली लाइन में प्रोग्राम का नाम है
      title = lines[i + 1] if i + 1 < len(lines) else "Aaj Tak News"

      # डिस्क्रिप्शन निकालें (जो 'UPCOMING' और कैटेगरी के बाद आता है)
      desc = title
      if i + 4 < len(lines):
        possible_desc = lines[i + 4]
        if not time_pattern.match(possible_desc) and possible_desc not in [
            "UPCOMING",
            "LIVE",
            "ENDED",
        ]:
          desc = possible_desc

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

      prog = ET.SubElement(
          tv,
          "programme",
          {"start": start_xml, "stop": stop_xml, "channel": CHANNEL_ID},
      )
      ET.SubElement(prog, "title", {"lang": "en"}).text = title
      ET.SubElement(prog, "desc", {"lang": "en"}).text = desc
      count += 1

  print(f"Total programs added: {count}")

  # XML डेटा को बाइट्स में तैयार करें ताकि दोनों फ़ाइलों में बिल्कुल एक जैसा डेटा जाए
  ET.indent(tv, space="  ", level=0)
  xml_bytes = ET.tostring(tv, encoding="utf-8", xml_declaration=True)

  # 1. epg.xml में सेव करें
  with open("epg.xml", "wb") as f_xml:
    f_xml.write(xml_bytes)

  # 2. बिल्कुल वही डेटा epg.xml.gz में कंप्रेस करके सेव करें
  with gzip.open("epg.xml.gz", "wb") as f_gz:
    f_gz.write(xml_bytes)

if __name__ == "__main__":
  fetch_and_generate()

