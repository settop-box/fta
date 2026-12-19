import os, re, glob

os.makedirs('.gh-pages/categories', exist_ok=True)
os.makedirs('.gh-pages/languages', exist_ok=True)
os.makedirs('.gh-pages/countries', exist_ok=True)

all_lines = []
by_cat = {}
by_lang = {}
by_country = {}

# main branch ke streams/*.m3u se padhega - iptv-org jaisa
for path in glob.glob('streams/*.m3u'):
    lines = open(path, encoding='utf-8', errors='ignore').read().splitlines()
    for i in range(len(lines)):
        if lines[i].startswith('#EXTINF'):
            extinf = lines[i]
            url = lines[i+1] if i+1 < len(lines) else ''
            if not url.startswith('http'):
                continue
            item = extinf + '\n' + url + '\n'
            all_lines.append(item)

            m = re.search(r'group-title="([^"]+)"', extinf)
            if m:
                by_cat.setdefault(m.group(1).lower(), []).append(item)

            m = re.search(r'tvg-language="([^"]+)"', extinf)
            if m:
                by_lang.setdefault(m.group(1).lower(), []).append(item)

            m = re.search(r'tvg-country="([^"]+)"', extinf)
            if m:
                by_country.setdefault(m.group(1).lower(), []).append(item)

def write(path, lines):
    with open(path, 'w', encoding='utf-8') as f:
        f.write('#EXTM3U x-tvg-url="https://settop-box.github.io/epg.xml"\n')
        f.writelines(lines)

write('.gh-pages/index.m3u', all_lines)
write('.gh-pages/index.category.m3u', all_lines)
write('.gh-pages/index.language.m3u', all_lines)
write('.gh-pages/index.country.m3u', all_lines)

for k, v in by_cat.items():
    write(f'.gh-pages/categories/{k}.m3u', v)
for k, v in by_lang.items():
    write(f'.gh-pages/languages/{k}.m3u', v)
for k, v in by_country.items():
    write(f'.gh-pages/countries/{k}.m3u', v)

print('Done', len(all_lines))
