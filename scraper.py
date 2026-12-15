import requests
from bs4 import BeautifulSoup
from datetime import datetime, timezone, timedelta
import re

# Yahan naye channels add karein (Channel ID, Naam, Logo URL, aur Page URL)
CHANNELS = [
    {
        "id": "aajtak.in",
        "name": "Aaj Tak",
        "logo": "https://intvschedule.com",
        "url": "https://intvschedule.com/channel/aaj-tak/"
    },
    # Naya channel add karne ke liye niche wala block copy karke uncomment (#) hatayein:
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

# 1. Sabhi Channels aur unke Logos add karna
for ch in CHANNELS:
    xml.append(f'  <channel id="{ch["id"]}">')
    xml.append(f'    <display-name>{ch["name"]}</display-name>')
    xml.append(f'    <icon src="{ch["logo"]}" />')
    xml.append('  </channel>')

# 2. Har Channel ke Programs, Pics aur Descriptions nikalna
for ch in CHANNELS:
    try:
        res = requests.get(ch["url"], headers=headers, timeout=15)
        soup = BeautifulSoup(res.text, "html.parser")
        
        # Har program ke heading (h3) ko pakad kar uske aas-paas ka time, pic aur desc nikalna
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
            
            # Program ki photo (thumbnail) nikalna
            img_tag = parent.find("img")
            prog_pic = img_tag["src"] if img_tag and img_tag.get("src") else ch["logo"]
            
            # Program ka description nikalna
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

with open("epg.xml", "w", encoding="utf-8") as f:
    f.write("\n".join(xml))

