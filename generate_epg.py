import gzip
import re
from datetime import datetime, timedelta
import xml.etree.ElementTree as ET
from bs4 import BeautifulSoup
import cloudscraper

URL = "https://intvschedule.com/channel/aaj-tak/"
CHANNEL_ID = "AajTak.in"
CHANNEL_NAME = "Aaj Tak"

def fetch_and_generate():
  # Cloudflare / Bot ब्लॉक से बचने के लिए cloudscraper का उपयोग
  scraper = cloudscraper.create_scraper(
      browser={"browser": "chrome", "platform": "windows", "mobile": False}
  )

  response = scraper.get(URL, timeout=20)
  print("Status Code:", response.status_code)
  response.raise_for_status()

  soup = BeautifulSoup(response.text, "html.parser")

  tv = ET.Element("tv", {"generator-info-name": "CustomEPG"})
  channel = ET.SubElement(tv, "channel", {"id": CHANNEL_ID})
  ET.SubElement(channel, "display-name").text = CHANNEL_NAME

  # भारतीय समय (IST) के हिसाब से आज की तारीख
  ist_now = datetime.utcnow() + timedelta(hours=5, minutes=30)
  today_str = ist_now.strftime("%Y%m%d")

  full_text = soup.get_text("\n")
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
      title = lines[i + 1] if i + 1 < len(lines) else "Aaj Tak News"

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

  ET.indent(tv, space="  ", level=0)
  xml_bytes = ET.tostring(tv, encoding="utf-8", xml_declaration=True)

  with open("epg.xml", "wb") as f_xml:
    f_xml.write(xml_bytes)

  with gzip.open("epg.xml.gz", "wb") as f_gz:
    f_gz.write(xml_bytes)

if __name__ == "__main__":
  fetch_and_generate()

