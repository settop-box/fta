import urllib.request
import gzip
import xml.etree.ElementTree as ET

urls = [
    "https://epgshare01.online/epgshare01/epg_ripper_IN1.xml.gz",
    "https://epgshare01.online/epgshare01/epg_ripper_IN2.xml.gz",
    "https://epgshare01.online/epgshare01/epg_ripper_IN3.xml.gz"
]

root = ET.Element("tv")

for url in urls:
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req) as response:
            with gzip.GzipFile(fileobj=response) as uncompressed:
                tree = ET.parse(uncompressed)
                for child in tree.getroot():
                    root.append(child)
        print(f"Successfully merged: {url}")
    except Exception as e:
        print(f"Error downloading {url}: {e}")

# epg.xml सेव करें
tree = ET.ElementTree(root)
tree.write("epg.xml", encoding="utf-8", xml_declaration=True)

# epg.xml.gz सेव करें
with open("epg.xml", "rb") as f_in:
    with gzip.open("epg.xml.gz", "wb") as f_out:
        f_out.writelines(f_in)

print("Done! epg.xml and epg.xml.gz generated.")
