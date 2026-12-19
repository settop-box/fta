import json, os

channels = {c['id']: c for c in json.load(open('channels.json'))}
feeds = {(f['channel'], f['feed']): f for f in json.load(open('feeds.json'))}
logos = {(l['channel'], l['feed']): l['url'] for l in json.load(open('logos.json'))}
streams = json.load(open('streams.json'))
cats = {c['id']: c['name'] for c in json.load(open('categories.json'))}
ctrs = {c['code']: c['name'] for c in json.load(open('countries.json'))}
langs = {l['code']: l['name'] for l in json.load(open('languages.json'))}

os.makedirs('streams', exist_ok=True)
os.makedirs('categories', exist_ok=True)
os.makedirs('languages', exist_ok=True)
os.makedirs('countries', exist_ok=True)

all_lines, cat_lines, lang_lines, country_lines = [], [], [], []
by_cat, by_lang, by_country = {}, {}, {}

for s in streams:
    ch = channels.get(s['channel'], {})
    fd = feeds.get((s['channel'], s['feed']), {})
    logo = logos.get((s['channel'], s['feed']), '')
    code = ch.get('country', 'IN')
    country = ctrs.get(code, code)
    lang_code = fd.get('languages','').split(';')[0].strip()
    lang = langs.get(lang_code, lang_code)
    cat_id = ch.get('categories','').split(';')[0].strip()
    cat = cats.get(cat_id, cat_id)
    group = cat  # Sirf News, News;India nahi

    line = f'#EXTINF:-1 tvg-id="{s["channel"]}@{s["feed"]}" tvg-name="{s["title"]}" tvg-logo="{logo}" tvg-language="{lang}" tvg-country="{country}" group-title="{group}",{s["title"]}\n{s["url"]}\n'
    all_lines.append(line)
    by_cat.setdefault(cat_id, []).append(line)
    by_lang.setdefault(lang_code, []).append(line)
    by_country.setdefault(code.lower(), []).append(line)

def write(path, lines):
    with open(path, 'w', encoding='utf-8') as f:
        f.write('#EXTM3U x-tvg-url="https://settop-box.github.io/epg.xml"\n')
        f.writelines(lines)

write('index.m3u', all_lines)
write('index.category.m3u', all_lines)
write('index.language.m3u', all_lines)
write('index.country.m3u', all_lines)

for cid, lines in by_cat.items():
    write(f'categories/{cid}.m3u', lines)
for lid, lines in by_lang.items():
    write(f'languages/{lid}.m3u', lines)
for cc, lines in by_country.items():
    write(f'countries/{cc}.m3u', lines)
    write(f'streams/{cc}.m3u', lines)

print('Done', len(all_lines))
