import os, re, glob, json

os.makedirs('.gh-pages/categories', exist_ok=True)
os.makedirs('.gh-pages/languages', exist_ok=True)
os.makedirs('.gh-pages/countries', exist_ok=True)

channels = {c['id']: c for c in json.load(open('channels.json'))}
feeds = {(f['channel'], f['feed']): f for f in json.load(open('feeds.json'))}
logos = {(l['channel'], l['feed']): l['url'] for l in json.load(open('logos.json'))}

# id aur name dono se pehchanega - business-news / Business News dono chalega
cats = {}
for c in json.load(open('categories.json')):
    cats[str(c['id']).lower()] = c['name']
    cats[str(c['name']).lower()] = c['name']
ctrs = {}
for c in json.load(open('countries.json')):
    ctrs[str(c['code']).lower()] = c['name']
    ctrs[str(c['name']).lower()] = c['name']
langs = {}
for l in json.load(open('languages.json')):
    langs[str(l['code']).lower()] = l['name']
    langs[str(l['name']).lower()] = l['name']

def clean(s):
    return re.sub(r'[^a-z0-9]+', '-', str(s).lower()).strip('-') or 'general'

def get_list(v):
    if isinstance(v, list):
        return [str(x).strip() for x in v if x]
    if isinstance(v, str):
        return [x.strip() for x in v.split(';') if x.strip()]
    return []

all_lines = []
by_cat = {}
by_lang = {}
by_country = {}

for path in glob.glob('streams/*.m3u'):
    lines = open(path, encoding='utf-8', errors='ignore').read().splitlines()
    for i in range(len(lines)):
        if lines[i].startswith('#EXTINF'):
            url = lines[i+1] if i+1 < len(lines) else ''
            if not url.startswith('http'):
                continue
            m = re.search(r'tvg-id="([^"]+)"', lines[i])
            if not m:
                continue
            parts = m.group(1).split('@')
            ch_id = parts[0]
            feed_id = parts[1] if len(parts) > 1 else ''
            ch = channels.get(ch_id, {})
            fd = feeds.get((ch_id, feed_id), {})
            logo = logos.get((ch_id, feed_id), '')

            cat_list = get_list(ch.get('categories'))
            cat_id = cat_list[0].lower() if cat_list else ''
            cat = cats.get(cat_id, '')
            if not cat:
                cat = 'General'

            lang_list = get_list(fd.get('languages'))
            lang_code = lang_list[0].lower() if lang_list else ''
            lang = langs.get(lang_code, '')
            if not lang:
                lang = 'Hindi'

            country_code = str(ch.get('country', 'IN')).lower().strip()
            country = ctrs.get(country_code, '')
            if not country:
                country = 'India'

            name = ch.get('name', ch_id) or ch_id

            extinf = f'#EXTINF:-1 tvg-id="{ch_id}@{feed_id}" tvg-name="{name}" tvg-logo="{logo}" tvg-language="{lang}" tvg-country="{country}" group-title="{cat}",{name}'
            item = extinf + '\n' + url + '\n'
            all_lines.append(item)
            by_cat.setdefault(clean(cat), []).append(item)
            by_lang.setdefault(clean(lang), []).append(item)
            by_country.setdefault(clean(country), []).append(item)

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
print('Categories:', sorted(by_cat.keys()))
print('Languages:', sorted(by_lang.keys()))
print('Countries:', sorted(by_country.keys()))
