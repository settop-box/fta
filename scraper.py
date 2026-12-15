import requests
from bs4 import BeautifulSoup
from datetime import datetime, timezone, timedelta
import re

url = "https://intvschedule.com/channel/aaj-tak/"
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

res = requests.get(url, headers=headers)
soup = BeautifulSoup(res.text, "html.parser")

# IST Timezone (UTC +5:30)
ist = timezone(timedelta(hours=5, minutes=30))
today_str = datetime.now(ist).strftime("%Y%m%d")

xml = [
    '<?xml version="1.0" encoding="UTF-8"?>',
    '<tv>',
    '  <channel id="aajtak.in"><display-name>Aaj Tak</display-name></channel>'
]

# Saare text ko ek saath lekar time-ranges aur titles nikalna
full_text = "\n".join([line.strip() for line in soup.get_text("\n").split("\n") if line.strip()])

# Pattern jo "12:00 AM - 12:10 AM" (chahe ek line mein ho ya 2 lines mein) aur agle title ko pakdega
pattern = re.compile(r"(\d{2}:\d{2}\s*[AP]M)\s*-\s*(\d{2}:\d{2}\s*[AP]M)\s*\n+([^\n]+)")

matches = pattern.findall(full_text)

for start_raw, end_raw, title in matches:
    try:
        # Extra spaces hatakar time parse karna
        s_clean = re.sub(r"\s+", " ", start_raw.strip())
        e_clean = re.sub(r"\s+", " ", end_raw.strip())
        
        t_start = datetime.strptime(s_clean, "%I:%M %p").strftime("%H%M%S")
        t_end = datetime.strptime(e_clean, "%I:%M %p").strftime("%H%M%S")
        
        # XML special characters (&, <, >) ko safe banana
        safe_title = title.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        
        xml.append(f'  <programme start="{today_str}{t_start} +0530" stop="{today_str}{t_end} +0530" channel="aajtak.in">')
        xml.append(f'    <title>{safe_title}</title>')
        xml.append('  </programme>')
    except Exception as e:
        continue

xml.append('</tv>')

with open("epg.xml", "w", encoding="utf-8") as f:
    f.write("\n".join(xml))

print(f"Total {len(matches)} programs added to epg.xml")


