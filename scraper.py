import requests
from bs4 import BeautifulSoup
from datetime import datetime
import re

url = "https://intvschedule.com/channel/aaj-tak/"
headers = {"User-Agent": "Mozilla/5.0"}
res = requests.get(url, headers=headers)
soup = BeautifulSoup(res.text, "html.parser")

today_str = datetime.now().strftime("%Y%m%d")
xml = ['<?xml version="1.0" encoding="UTF-8"?>', '<tv>', '  <channel id="aajtak.in"><display-name>Aaj Tak</display-name></channel>']

text_blocks = soup.get_text("\n").split("\n")
clean_lines = [line.strip() for line in text_blocks if line.strip()]

time_pattern = re.compile(r"^(\d{2}:\d{2}\s*[AP]M)\s*-$")

for i in range(len(clean_lines) - 3):
    m_start = time_pattern.match(clean_lines[i])
    if m_start:
        start_raw = m_start.group(1)
        end_raw = clean_lines[i+1]
        title = clean_lines[i+2]
        
        try:
            t_start = datetime.strptime(start_raw, "%I:%M %p").strftime("%H%M%S")
            t_end = datetime.strptime(end_raw, "%I:%M %p").strftime("%H%M%S")
            xml.append(f'  <programme start="{today_str}{t_start} +0530" stop="{today_str}{t_end} +0530" channel="aajtak.in">')
            xml.append(f'    <title>{title}</title>')
            xml.append('  </programme>')
        except:
            pass

xml.append('</tv>')

with open("epg.xml", "w", encoding="utf-8") as f:
    f.write("\n".join(xml))

