import csv
def load(n):
    with open(f'data/{n}.csv', encoding='utf-8') as f:
        return list(csv.DictReader(f))

channels = {c['id']: c for c in load('channels')}
feeds = {(f['channel'], f['feed']): f for f in load('feeds')}
logos = {(l['channel'], l['feed']): l['url'] for l in load('logos')}
streams = load('streams')
categories = {c['id']: c['name'] for c in load('categories')}
countries = {c['code']: c['name'] for c in load('countries')}
languages = {l['code']: l['name'] for l in load('languages')}

files = {'playlist.m3u': [], 'in.m3u': [], 'us.m3u': [], 'gb.m3u': []}

for s in streams:
    ch = channels.get(s['channel'], {})
    fd = feeds.get((s['channel'], s['feed']), {})
    logo = logos.get((s['channel'], s['feed']), '')
    code = ch.get('country', s['channel'].split('.')[-1].upper())
    country = countries.get(code, code)
    lang = ';'.join(languages.get(x.strip(), x.strip()) for x in fd.get('languages', '').split(';') if x.strip())
    cat = ';'.join(categories.get(x, x) for x in ch.get('categories', '').split(';') if x)
    group = f"{cat};{country}" if cat else country
    line = f'#EXTINF:-1 tvg-id="{s["channel"]}@{s["feed"]}" tvg-name="{s["title"]}" tvg-logo="{logo}" tvg-language="{lang}" tvg-country="{country}" group-title="{group}",{s["title"]}\n{s["url"]}\n'
    files['playlist.m3u'].append(line)
    if code.lower() in ('in', 'us', 'gb'):
        files[code.lower() + '.m3u'].append(line)

for name, lines in files.items():
    with open(name, 'w', encoding='utf-8') as f:
        f.write('#EXTM3U x-tvg-url="https://settop-box.github.io/epg.xml"\n')
        f.writelines(lines)

print('Done', len(streams))
