import cloudscraper
from bs4 import BeautifulSoup
from datetime import datetime, timezone, timedelta
import re
import gzip

CHANNELS = [
    {
        "id": "aajtak.in",
        "name": "Aaj Tak",
        "logo": "https://i.ibb.co/1t35k56t/Aaj-Tak.png",
        "url": "https://intvschedule.com/channel/aaj-tak/"
    },
    # Naya channel add karne ke liye niche wala block copy karke '#' hatayein:
    # {
    #     "id": "zeenews.in",
    #     "name": "Zee News",
    #     "logo": "https://example.com",
    #     "url": "https://intvschedule.com" + "/channel/zee-news/"
    # },
]

scraper = cloudscraper.create_scraper()
ist = timezone(timedelta(hours=5, minutes=30))
today_str = datetime.now(ist).strftime("%Y%m%d")

xml = ['<?xml version="1.0" encoding="UTF-8"?>', '<tv>']

for ch in CHANNELS:
    xml.append(f'  <channel id="{ch["id"]}">')
    xml.append(f'    <display-name>{ch["name"]}</display-name>')
    xml.append(f'    <icon src="{ch["logo"]}" />')
    xml.append('  </channel>')

for ch in CHANNELS:
    try:
        res = scraper.get(ch["url"], timeout=20)
        print(f"Fetching {ch['name']} -> Status: {res.status_code}")
        soup = BeautifulSoup(res.text, "html.parser")
        
        count = 0
        for h3 in soup.find_all("h3"):
            title = h3.get_text(strip=True)
            if not title or title in ["Explore", "Legal", "Frequently Asked Questions"]:
                continue
                
            # H3 ke upar wale container (parent ya grandparent) mein time aur image dhundhna
            container = h3.parent
            block_text = container.get_text("\n") if container else ""
            time_match = re.search(r"(\d{2}:\d{2}\s*[AP]M)\s*-\s*(\d{2}:\d{2}\s*[AP]M)", block_text)
            
            if not time_match and container and container.parent:
                container = container.parent
                block_text = container.get_text("\n")
                time_match = re.search(r"(\d{2}:\d{2}\s*[AP]M)\s*-\s*(\d{2}:\d{2}\s*[AP]M)", block_text)
                
            if not time_match:
                continue
                
            s_clean = re.sub(r"\s+", " ", time_match.group(1).strip())
            e_clean = re.sub(r"\s+", " ", time_match.group(2).strip())
            t_start = datetime.strptime(s_clean, "%I:%M %p").strftime("%H%M%S")
            t_end = datetime.strptime(e_clean, "%I:%M %p").strftime("%H%M%S")
            
            # Program Thumbnail nikalna
            img_tag = container.find("img")
            prog_pic = img_tag["src"] if img_tag and img_tag.get("src") else ch["logo"]
            
            # Description nikalna
            lines = [l.strip() for l in block_text.split("\n") if l.strip()]
            desc = ""
            for l in reversed(lines):
                if l != title and l not in ["UPCOMING", "LIVE", "News", "Entertainment"] and not re.search(r"\d{2}:\d{2}", l):
                    desc = l
                    break
            
            safe_title = title.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            safe_desc = desc.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            
            xml.append(f'  <programme start="{today_str}{t_start} +0530" stop="{today_str}{t_end} +0530" channel="{ch["id"]}">')
            xml.append(f'    <title>{safe_title}</title>')
            if safe_desc:
                xml.append(f'    <desc>{safe_desc}</desc>')
            xml.append(f'    <icon src="{prog_pic}" />')
            xml.append('  </programme>')
            count += 1
            
        print(f"Added {count} programs for {ch['name']}")
    except Exception as e:
        print(f"Error fetching {ch['name']}: {e}")

xml.append('</tv>')
final_xml = "\n".join(xml)

with open("epg.xml", "w", encoding="utf-8") as f:
    f.write(final_xml)

with gzip.open("epg.xml.gz", "wb") as f_gz:
    f_gz.write(final_xml.encode("utf-8"))
    

