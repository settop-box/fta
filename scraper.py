import requests
from bs4 import BeautifulSoup
from datetime import datetime, timezone, timedelta
import re
import gzip

# Yahan naye channels add karein
CHANNELS = [
    {
        "id": "aajtak.in",
        "name": "Aaj Tak",
        "logo": "https://intvschedule.com",
        "url": "https://intvschedule.com/channel/aaj-tak/"
    },
    # Naya channel add karne ke liye niche wala block copy karke '#' hatayein:
    # {
    #     "id": "zeenews.in",
    #     "name": "Zee News",
    #     "logo": "https://intvschedule.com",
    #     "url": "https://intvschedule.com/channel/zee-news/"
    # },
]

headers = {"User-Agent": "Mozilla/5.0"}
ist = timezone(timedelta(hours=5, minutes=30))
today_str = datetime.now(ist).strftime("%Y%m%d")

xml = ['<?xml version="1.0" encoding="UTF-8"?>', '<tv>']

# 1. Channels aur Logos
for ch in CHANNELS:
    xml.append(f'  <channel id="{ch["id"]}">')
    xml.append(f'    <display-name>{ch["name"]}</display-name>')
    xml.append(f'    <icon src="{ch["logo"]}" />')
    xml.append('  </channel>')

# 2. Programs, Pics aur Descriptions
for ch in CHANNELS:
    try:
        res = requests.get(ch["url"], headers=headers, timeout=15)
        soup = BeautifulSoup(res.text, "html.parser")
        
        for h3 in soup.find_all("h3"):
            title = h3.get_text(strip=True)
            parent = h3.parent
            if not parent:
                continue
                
            block_text = parent.get_text("\n")
            time_match = re.search(r"(\d{2}:\d{2}\s*[AP]M)\s*-\s*(\d{2}:\d{2}\s*[AP]M)", block_text)
            if not time_match:
                continue
                
            s_clean = re.sub(r"\s+", " ", time_match.group(1).strip())
            e_clean = re.sub(r"\s+", " ", time_match.group(2).strip())
            t_start = datetime.strptime(s_clean, "%I:%M %p").strftime("%H%M%S")
            t_end = datetime.strptime(e_clean, "%I:%M %p").strftime("%H%M%S")
            
            # Program Thumbnail
            img_tag = parent.find("img")
            prog_pic = img_tag["src"] if img_tag and img_tag.get("src") else ch["logo"]
            
            # Program Description
            lines = [l.strip() for l in block_text.split("\n") if l.strip()]
            desc = lines[-1] if len(lines) > 3 and lines[-1] not in ["UPCOMING", "News"] else ""
            
            safe_title = title.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            safe_desc = desc.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            
            xml.append(f'  <programme start="{today_str}{t_start} +0530" stop="{today_str}{t_end} +0530" channel="{ch["id"]}">')
            xml.append(f'    <title>{safe_title}</title>')
            if safe_desc:
                xml.append(f'    <desc>{safe_desc}</desc>')
            xml.append(f'    <icon src="{prog_pic}" />')
            xml.append('  </programme>')
    except Exception as e:
        print(f"Error fetching {ch['name']}: {e}")

xml.append('</tv>')
final_xml = "\n".join(xml)

# 1. Normal epg.xml save karna
with open("epg.xml", "w", encoding="utf-8") as f:
    f.write(final_xml)

# 2. Compressed epg.xml.gz save karna (bilkul same content ke saath)
with gzip.open("epg.xml.gz", "wb") as f_gz:
    f_gz.write(final_xml.encode("utf-8"))

print("Successfully generated both epg.xml and epg.xml.gz!")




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


