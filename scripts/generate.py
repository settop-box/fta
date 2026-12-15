import os
import re
from collections import defaultdict

INPUT_FILE = "custom.m3u"
DEFAULT_HEADER = '#EXTM3U x-tvg-url="https://settop-box.github.io/fta/epg.xml.gz"'

# Folders create karna
os.makedirs("categories", exist_ok=True)
os.makedirs("languages", exist_ok=True)
os.makedirs("countries", exist_ok=True)

def clean_filename(name):
    if not name or name.strip() == "":
        return "undefined"
    cleaned = re.sub(r'[^a-zA-Z0-9_-]', '_', name.strip().lower())
    return re.sub(r'_+', '_', cleaned).strip('_') or "undefined"

def parse_m3u(file_path):
    channels = []
    header = DEFAULT_HEADER
    if not os.path.exists(file_path):
        print(f"Error: {file_path} nahi mili!")
        return header, channels

    with open(file_path, "r", encoding="utf-8") as f:
        lines = [line.strip() for line in f if line.strip()]

    # Pehli line se exact #EXTM3U header lena
    if lines and lines[0].startswith("#EXTM3U"):
        header = lines[0]

    i = 0
    while i < len(lines):
        if lines[i].startswith("#EXTINF"):
            extinf = lines[i]
            url = ""
            extra_lines = []
            i += 1
            while i < len(lines) and not lines[i].startswith("#EXTINF"):
                if lines[i].startswith("#"):
                    extra_lines.append(lines[i])
                else:
                    url = lines[i]
                    i += 1
                    break
                i += 1

            if url:
                lang_match = re.search(r'tvg-language="([^"]*)"', extinf)
                country_match = re.search(r'tvg-country="([^"]*)"', extinf)
                group_match = re.search(r'group-title="([^"]*)"', extinf)
                name_match = extinf.split(",")[-1].strip()

                channels.append({
                    "extinf": extinf,
                    "extra": extra_lines,
                    "url": url,
                    "name": name_match,
                    "language": lang_match.group(1) if lang_match else "Undefined",
                    "country": country_match.group(1) if country_match else "Undefined",
                    "category": group_match.group(1) if group_match else "Undefined"
                })
        else:
            i += 1
    return header, channels

def write_playlist(filepath, header, channel_list):
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(header + "\n")
        for ch in channel_list:
            f.write(ch["extinf"] + "\n")
            for ex in ch["extra"]:
                f.write(ex + "\n")
            f.write(ch["url"] + "\n")

def main():
    header, channels = parse_m3u(INPUT_FILE)
    if not channels:
        return

    # 1. Main index.m3u
    write_playlist("index.m3u", header, channels)

    by_category = defaultdict(list)
    by_language = defaultdict(list)
    by_country = defaultdict(list)

    for ch in channels:
        cats = [c.strip() for c in ch["category"].split(";") if c.strip()] or ["Undefined"]
        langs = [l.strip() for l in ch["language"].split(";") if l.strip()] or ["Undefined"]
        countries = [c.strip() for c in ch["country"].split(";") if c.strip()] or ["Undefined"]

        for c in cats:
            by_category[c].append(ch)
        for l in langs:
            by_language[l].append(ch)
        for c in countries:
            by_country[c].append(ch)

    def save_grouped(data_dict, folder_name, index_filename):
        all_sorted_channels = []
        for group_name in sorted(data_dict.keys()):
            fname = clean_filename(group_name) + ".m3u"
            filepath = os.path.join(folder_name, fname)
            write_playlist(filepath, header, data_dict[group_name])

            for ch in data_dict[group_name]:
                modified_extinf = re.sub(r'group-title="[^"]*"', f'group-title="{group_name}"', ch["extinf"])
                if 'group-title=' not in modified_extinf:
                    modified_extinf = modified_extinf.replace("#EXTINF:-1", f'#EXTINF:-1 group-title="{group_name}"')
                
                ch_copy = ch.copy()
                ch_copy["extinf"] = modified_extinf
                all_sorted_channels.append(ch_copy)

        write_playlist(index_filename, header, all_sorted_channels)

    save_grouped(by_category, "categories", "index.category.m3u")
    save_grouped(by_language, "languages", "index.language.m3u")
    save_grouped(by_country, "countries", "index.country.m3u")
    print("Saari playlists EPG header ke saath generate ho gayi hain!")

if __name__ == "__main__":
    main()
    
