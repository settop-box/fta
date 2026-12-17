import re
import requests

# अपना सोर्स M3U या EPG लिंक यहाँ डालें
SOURCE_URL = "https://iptv-org.github.io/iptv/countries/in.m3u"

response = requests.get(SOURCE_URL)
content = response.text

# ?lock=... को हटाकर ओरिजिनल लोगो URL बनाना
updated_content = re.sub(
    r"(https://dtil\.tmsimg\.com/assets/[^\s\"']+\.png)\?lock=[0-9x]+",
    r"\1",
    content,
)

# अपडेटेड M3U फाइल सेव करना
with open("updated_playlist.m3u", "w", encoding="utf-8") as f:
  f.write(updated_content)

print("Logos and tvg-names updated successfully!")
