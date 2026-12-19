import csv, os
def load(n):
    with open(f'data/{n}.csv', encoding='utf-8') as f:
        return list(csv.DictReader(f))
channels = {c['id']: c for c in load('channels')}
feeds = {(f['channel'], f['feed']): f for f in load('feeds')}
logos = {(l['channel'], l['feed']): l['url'] for l in load('logos')}
streams = load('streams')
categories = {c['id']: c['name'] for c in load('categories')}
countries = {c['code']: c['name'] for c in load('countries')}

files = {'playlist.m3u': [], 'in.m3u': [], 'us.m3u': [], 'gb.m3u': []}
for s in streams:
    ch = channels.get(s['channel'], {})
    fd = feeds.get((s['channel'], s['feed']), {})
    logo = logos.get((s['channel'], s['feed']), '')
    country = ch.get('country', s['channel'].split('.')[-1].upper())
    cat = ';'.join(categories.get(x, x) for x in ch.get('categories', '').split(';') if x)
    group = f"{cat};{countries.get(country, country)}" if cat else countries.get(country, country)
    line = f'#EXTINF:-1 tvg-id="{s["channel"]}@{s["feed"]}" tvg-name="{s["title"]}" tvg-logo="{logo}" group-title="{group}",{s["title"]}\n{s["url"]}\n'
    files['playlist.m3u'].append(line)
    code = country.lower()
    if code in ('in', 'us', 'gb'):
        files[code + '.m3u'].append(line)
for name, lines in files.items():
    open(name, 'w', encoding='utf-8').write('#EXTM3U x-tvg-url="https://settop-box.github.io/epg.xml"\n' + ''.join(lines))
print('Done', len(streams))
