"""Builds the website from the files in this folder.

Run from the project folder:  python3 source/build.py
Needs only Python 3. Never edit index.html by hand: this script overwrites it.
"""
import html
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
SITE = HERE.parent
DAYS = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday']

TITLE = 'Lush Nail Bar Dunwoody | Nail salon at Perimeter Expo'
DESCRIPTION = ('Manicures, SNS dip, Gel-X, acrylics and nine specialty pedicures at Lush Nail Bar, '
               '1161 Hammond Dr, Dunwoody, GA. See hours, book online or call {phone}.')


def esc(text):
    return html.escape(str(text), quote=False)


def link(url):
    return html.escape(url, quote=True)


def minutes(clock):
    """'09:30' -> 570"""
    h, m = clock.split(':')
    return int(h) * 60 + int(m)


def pretty(clock):
    """'19:45' -> '7:45 PM'"""
    h, m = map(int, clock.split(':'))
    return f"{h % 12 or 12}{f':{m:02d}' if m else ''} {'AM' if h < 12 else 'PM'}"


def span(day):
    return f"{pretty(day['open'])} to {pretty(day['close'])}" if day else 'Closed'


# ---------- logo ----------
def bloom():
    petal = 'M0-6C-7-7-10-14-9.4-24C-8.8-34-4-43 0-46C4-43 8.8-34 9.4-24C10-14 7-7 0-6Z'
    tip = 'M-6.7-35.5Q0-31.5 6.7-35.5C4.9-40.5 2-44.5 0-46C-2-44.5-4.9-40.5-6.7-35.5Z'
    back = ''.join(f'<g transform="rotate({i*45+22.5})"><path fill="var(--p2,#f2a0ad)" d="{petal}"/>'
                   f'<path fill="var(--p3,#e2b04e)" d="{tip}"/></g>' for i in range(8))
    front = ''.join(f'<g transform="rotate({i*45}) scale(.7)"><path fill="var(--p1,#d3143c)" '
                    f'stroke="var(--ps,#07402f)" stroke-width="2.6" d="{petal}"/></g>' for i in range(8))
    return back + front


def favicon():
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="-56 -56 112 112">'
           f'<rect x="-56" y="-56" width="112" height="112" rx="26" fill="#07402f"/>{bloom()}</svg>')
    return re.sub(r'var\(--\w+,(#\w+)\)', r'\1', svg)


# ---------- page sections ----------
def pedicures(items):
    return ''.join(
        f'<li style="--i:{i}"><span class="nail"><img src="assets/{p["image"]}" width="260" height="608" alt="" '
        f'loading="lazy" decoding="async"></span><h3>{esc(p["name"])}</h3><p>{p["minutes"]} min</p></li>'
        for i, p in enumerate(items))


def menu(groups):
    def row(s):
        time = f'<span class="t">{s["minutes"]} min</span>' if s['minutes'] else ''
        return f'<li><span>{esc(s["name"])}</span>{time}</li>'
    return ''.join(f'<section><h3>{esc(g["group"])}</h3><ul>{"".join(map(row, g["services"]))}</ul></section>'
                   for g in groups)


def reviews(items):
    return '\n'.join(
        f'<figure{" class=" + chr(34) + "lead" + chr(34) if i == 0 else ""}><blockquote>“{esc(r["quote"])}”</blockquote>'
        f'<figcaption><b>{esc(r["name"])}</b> on {esc(r["about"])}</figcaption></figure>'
        for i, r in enumerate(items))


def hours_table(hours):
    return ''.join(f'<tr data-d="{DAYS.index(d)}"><th scope="row">{d}</th><td>{span(hours[d])}</td></tr>'
                   for d in DAYS[1:] + DAYS[:1])


def holiday_note(holidays):
    if not holidays:
        return ''
    return '<p id="holiday">Holiday hours: ' + ' '.join(
        f'{esc(h["name"])}, {span(h) if h.get("open") else "closed"}.' for h in holidays) + '</p>'


def hours_for_script(hours, holidays):
    pair = lambda d: [minutes(d['open']), minutes(d['close'])] if d and d.get('open') else [0, 0]
    # A closed day is [0, 0], so the page says "Closed now".
    return json.dumps({'week': [pair(hours[d]) for d in DAYS],
                       'special': {h['date']: pair(h) for h in holidays},
                       'lastHoliday': max((h['date'] for h in holidays), default='')}, separators=(',', ':'))


def google_data(c, phone_link):
    """Structured data that helps Google show the address, hours and phone number."""
    url, groups = c['salon']['site_url'], {}
    for d in DAYS[1:] + DAYS[:1]:
        if c['hours'][d]:
            groups.setdefault((c['hours'][d]['open'], c['hours'][d]['close']), []).append(d)
    kind = 'OpeningHoursSpecification'
    opening = [{'@type': kind, 'dayOfWeek': ds if len(ds) > 1 else ds[0], 'opens': o, 'closes': e}
               for (o, e), ds in groups.items()]
    opening += [{'@type': kind, 'opens': h.get('open') or '00:00', 'closes': h.get('close') or '00:00',
                 'validFrom': h['date'], 'validThrough': h['date']} for h in c['holidays']]
    return json.dumps({
        '@context': 'https://schema.org', '@type': 'NailSalon', 'name': 'Lush Nail Bar Dunwoody', 'url': url,
        'telephone': re.sub(r'(\+1)(\d{3})(\d{3})(\d{4})', r'\1-\2-\3-\4', phone_link),
        'image': url + 'og.jpg', 'logo': url + 'icon-512.png',
        'address': {'@type': 'PostalAddress', 'streetAddress': '1161 Hammond Dr Suite 100',
                    'addressLocality': 'Dunwoody', 'addressRegion': 'GA', 'postalCode': '30346',
                    'addressCountry': 'US'},
        'geo': {'@type': 'GeoCoordinates', 'latitude': 33.9196344, 'longitude': -84.3420241},
        'openingHoursSpecification': opening,
        'potentialAction': {'@type': 'ReserveAction', 'target': c['salon']['booking_url']},
    }, separators=(',', ':'))


def build():
    c = json.loads((HERE / 'content.json').read_text('utf-8'))
    salon, launch = c['salon'], c['launch']
    hidden = launch['hidden_from_search']
    phone_link = '+1' + re.sub(r'\D', '', salon['phone'])

    missing = [p['image'] for p in c['pedicures'] if not (SITE / 'assets' / p['image']).exists()]
    if missing:
        raise SystemExit('These pictures are not in the assets folder: ' + ', '.join(missing))

    values = {
        'CSS': (HERE / 'style.css').read_text('utf-8'),
        'JS': (HERE / 'app.js').read_text('utf-8'),
        'HOURS_DATA': hours_for_script(c['hours'], c['holidays']),
        'TITLE': TITLE,
        'DESCRIPTION': DESCRIPTION.format(phone=salon['phone']),
        'SEARCH_TAG': '<meta name="robots" content="noindex">\n' if hidden else '',
        'CONCEPT_NOTE': '<p class="fine">Independent redesign concept, not yet the salon’s official website.</p>\n'
                        if launch['show_concept_note'] else '',
        'GOOGLE_DATA': google_data(c, phone_link),
        'LOGO': f'<svg class="mark" viewBox="-48 -48 96 96" aria-hidden="true">{bloom()}</svg>',
        'SITE_URL': salon['site_url'],
        'PHONE': salon['phone'],
        'PHONE_LINK': phone_link,
        'BOOKING_URL': link(salon['booking_url']),
        'DIRECTIONS_URL': link(salon['directions_url']),
        'REVIEWS_URL': link(salon['google_reviews_url']),
        'FACEBOOK_URL': link(salon['facebook_url']),
        'RATING': salon['google_rating'],
        'REVIEW_COUNT': salon['google_review_count'],
        'PEDICURES': pedicures(c['pedicures']),
        'MENU': menu(c['menu']),
        'REVIEWS': reviews(c['reviews']),
        'HOURS': hours_table(c['hours']),
        'HOLIDAY_NOTE': holiday_note(c['holidays']),
    }
    page = (HERE / 'page.html').read_text('utf-8')
    for name, value in values.items():
        page = page.replace('{{' + name + '}}', value)
    left = re.findall(r'\{\{[A-Z_]+\}\}', page)
    if left:
        raise SystemExit('No value for: ' + ', '.join(sorted(set(left))))

    (SITE / 'index.html').write_text(page, 'utf-8')
    (SITE / 'favicon.svg').write_text(favicon(), 'utf-8')
    (SITE / '.nojekyll').write_text('')
    url, sitemap = salon['site_url'], SITE / 'sitemap.xml'
    if hidden:
        (SITE / 'robots.txt').write_text('User-agent: *\nAllow: /\n')
        sitemap.unlink(missing_ok=True)
    else:
        (SITE / 'robots.txt').write_text(f'User-agent: *\nAllow: /\nSitemap: {url}sitemap.xml\n')
        sitemap.write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/'
                           f'sitemap/0.9"><url><loc>{url}</loc></url></urlset>\n')
    print('Built index.html.', 'Hidden from search engines.' if hidden else 'Visible to search engines.')


if __name__ == '__main__':
    build()
