import requests
from bs4 import BeautifulSoup
from datetime import datetime, timezone, timedelta
import re
import gzip

# ==========================================
# YAHAN NAYE CHANNELS ADD KAREIN
# ==========================================
CHANNELS = [
    {
        "id": "AajTak.in",
        "name": "Aaj Tak HD",
        "logo": "https://ik.imagekit.io/settopboxfta/Aaj_Tak_HD.png",
        "url": "https://intvschedule.com/channel/aaj-tak/"
    },
    {
        "id": "AajTak.in",
        "name": "Aaj Tak",
        "logo": "https://ik.imagekit.io/settopboxfta/Aaj_Tak.png",
        "url": "https://intvschedule.com/channel/aaj-tak/"
    },
    {
        "id": "AssamTalks.in",
        "name": "Assam Talks",
        "logo": "https://ik.imagekit.io/settopboxfta/Assam_Talks.png",
        "url": "https://intvschedule.com/channel/assam-talks/"
    },
    {
        "id": "DY365.in",
        "name": "DY365",
        "logo": "https://ik.imagekit.io/settopboxfta/DY_365.png",
        "url": "https://intvschedule.com/channel/dy365/"
    },
    {
        "id": "GoodNewsToday.in",
        "name": "Good News Today",
        "logo": "https://ik.imagekit.io/settopboxfta/Good_News_Today.png",
        "url": "https://intvschedule.com/channel/good-news/"
    },
    {
        "id": "IndiaToday.in",
        "name": "India Today",
        "logo": "https://ik.imagekit.io/settopboxfta/India_Today.png",
        "url": "https://intvschedule.com/channel/india-today/"
    },
    {
        "id": "JonackTV.in",
        "name": "Jonack TV",
        "logo": "https://ik.imagekit.io/settopboxfta/Jonack.png",
        "url": "https://intvschedule.com/channel/jonack-tv/"
    }
    
]

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

ist = timezone(timedelta(hours=5, minutes=30))
today_str = datetime.now(ist).strftime("%Y%m%d")

xml = ['<?xml version="1.0" encoding="UTF-8"?>', '<tv>']

# 1. Sabhi Channels aur unke Logos XML mein add karna
for ch in CHANNELS:
    xml.append(f'  <channel id="{ch["id"]}">')
    xml.append(f'    <display-name>{ch["name"]}</display-name>')
    xml.append(f'    <icon src="{ch["logo"]}" />')
    xml.append('  </channel>')

# 2. Har Channel ka Schedule aur Program Pics nikalna
for ch in CHANNELS:
    try:
        res = requests.get(ch["url"], headers=headers, timeout=15)
        soup = BeautifulSoup(res.text, "html.parser")
        
        # Page ke saare program images (downloaded-images) ka map banana
        prog_pics = {}
        for img in soup.find_all("img"):
            alt = img.get("alt", "").strip()
            src = img.get("src", "").strip()
            if alt and "downloaded-images" in src:
                prog_pics[alt] = src

        full_text = "\n".join([line.strip() for line in soup.get_text("\n").split("\n") if line.strip()])
        pattern = re.compile(r"(\d{2}:\d{2}\s*[AP]M)\s*-\s*(\d{2}:\d{2}\s*[AP]M)\s*\n+([^\n]+)")
        matches = pattern.findall(full_text)

        for start_raw, end_raw, title in matches:
            try:
                s_clean = re.sub(r"\s+", " ", start_raw.strip())
                e_clean = re.sub(r"\s+", " ", end_raw.strip())
                
                t_start = datetime.strptime(s_clean, "%I:%M %p").strftime("%H%M%S")
                t_end = datetime.strptime(e_clean, "%I:%M %p").strftime("%H%M%S")
                
                safe_title = title.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
                # Agar show ki pic mile toh woh lagayein, warna channel logo lagayein
                pic_url = prog_pics.get(title.strip(), ch["logo"])
                
                xml.append(f'  <programme start="{today_str}{t_start} +0530" stop="{today_str}{t_end} +0530" channel="{ch["id"]}">')
                xml.append(f'    <title>{safe_title}</title>')
                xml.append(f'    <icon src="{pic_url}" />')
                xml.append('  </programme>')
            except Exception:
                continue

        print(f"Total {len(matches)} programs added for {ch['name']}")
    except Exception as e:
        print(f"Error fetching {ch['name']}: {e}")

xml.append('</tv>')
final_xml = "\n".join(xml)

# 1. epg.xml save karna
with open("epg.xml", "w", encoding="utf-8") as f:
    f.write(final_xml)

# 2. epg.xml.gz save karna (same data)
with gzip.open("epg.xml.gz", "wb") as f_gz:
    f_gz.write(final_xml.encode("utf-8"))


