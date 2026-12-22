# Builds one shop's website from client.json.
# Once on a new computer: npm ci --ignore-scripts (needs Node.js; makes the customer page smaller)
#   python build.py                 (uses client.json)
#   python build.py clients/abc.json (uses another config file)
# Writes: index.html, owner/index.html, demo.html, catalogue-*.json, src/features/<version>/, manifest.webmanifest, owner.webmanifest, CNAME, app icons,
#         apps-script/Index.html, apps-script/Core.gs, apps-script/Config.gs
# Code.gs is not generated: it reads everything shop-specific from Config.gs.
import hashlib, html, json, os, re, subprocess, sys

d = os.path.dirname(os.path.abspath(__file__))
r = lambda p: open(os.path.join(d, p), encoding='utf-8').read()
def w(p, s):
    os.makedirs(os.path.dirname(os.path.join(d, p)) or d, exist_ok=True)
    open(os.path.join(d, p), 'w', encoding='utf-8', newline='\n').write(s)

cfg_path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(d, 'client.json')
try:
    C = json.load(open(cfg_path, encoding='utf-8'))
except json.JSONDecodeError as e:
    sys.exit(f'client.json is not valid JSON: {e}\n(Look for a missing comma or quote near that line.)')

# ---------- check the config ----------
errors, warns = [], []
S = C.get('shop', {})
name = str(S.get('name', '')).strip()
sub = str(S.get('sub', '')).strip()
logo = str(S.get('logoLetter', '') or name[:1]).strip()
if not name: errors.append('shop.name is empty')
if name == 'Your Shop Name': warns.append('shop.name is still "Your Shop Name"')
if not 1 <= len(logo) <= 2: errors.append('shop.logoLetter must be 1 or 2 characters')
phone = re.sub(r'[\s-]', '', str(S.get('phone', '')))
if phone and not re.fullmatch(r'(\+91)?[6-9]\d{9}', phone): errors.append(f'shop.phone "{phone}" is not a 10-digit Indian mobile number')
upi = str(S.get('upiId', '')).strip()
if upi and not re.fullmatch(r'[\w.\-]{2,256}@[a-zA-Z][a-zA-Z0-9.]{1,64}', upi): errors.append(f'shop.upiId "{upi}" does not look like a UPI ID (name@bank)')
if not upi: warns.append('shop.upiId is empty: customers will not see a UPI pay button (the owner can add it later in Settings)')
review = str(S.get('googleReviewLink', '')).strip()
if review and not review.startswith('https://'): errors.append('shop.googleReviewLink must start with https://')
H = S.get('hours', {}) or {}
V = S.get('visitBooking', {}) or {}
for k in ('open', 'close'):
    if H.get(k) and not re.fullmatch(r'([01]\d|2[0-3]):[0-5]\d', H[k]): errors.append(f'shop.hours.{k} must look like 10:00 (24-hour)')
col = C.get('colors', {})
for k in ('primary', 'accent', 'background'):
    if not re.fullmatch(r'#[0-9a-fA-F]{6}', str(col.get(k, ''))): errors.append(f'colors.{k} must be a colour like #1f4e8c')
domain = str(C.get('domain', '')).strip().lower()
domain = re.sub(r'^https?://', '', domain).strip('/')
if domain and not re.fullmatch(r'([a-z0-9-]+\.)+[a-z]{2,}', domain): errors.append(f'domain "{domain}" is not a domain name like myshop.in')
G = C.get('google', {})
account = str(G.get('account', '')).strip().lower()
if account and not re.fullmatch(r'[^@\s]+@[^@\s]+\.[a-z]{2,}', account): errors.append('google.account must be an email address')
api = str(G.get('customerLink', '')).strip()
if api and not re.fullmatch(r'https://script\.google\.com/macros/s/[\w-]+/exec', api): errors.append('google.customerLink must be the Apps Script "Customers" web app URL ending in /exec')
gcid = str(G.get('signInClientId', '')).strip()
if gcid and not re.fullmatch(r'[\w-]+\.apps\.googleusercontent\.com', gcid): errors.append('google.signInClientId must be a Google OAuth client ID ending in .apps.googleusercontent.com')
if gcid and not account: errors.append('google.account is needed when google.signInClientId is set (only that Google account can open owner tools)')
prefix = str(C.get('requestIdPrefix', 'EM')).strip().upper()
if not re.fullmatch(r'[A-Z]{1,4}', prefix): errors.append('requestIdPrefix must be 1 to 4 English letters, like EM')
pin = str(C.get('demoPin', '123456'))
if not 6 <= len(pin) <= 32: errors.append('demoPin must be 6 to 32 characters')
services, seen = [], set()
for i, s in enumerate(C.get('services', [])):
    sid = str(s.get('id', ''))
    if not re.fullmatch(r'[a-z0-9_-]{2,30}', sid): errors.append(f'services[{i}].id "{sid}" must be lowercase letters/numbers, like "aadhaar"'); continue
    if sid in seen: errors.append(f'services: id "{sid}" is used twice')
    seen.add(sid)
    try: fee = float(s.get('fee', 0))
    except (TypeError, ValueError): errors.append(f'services "{sid}": fee must be a number'); continue
    if not s.get('en'): errors.append(f'services "{sid}": "en" (English name) is empty')
    o = {'id': sid, 'en': s.get('en', ''), 'hi': s.get('hi', ''), 'fee': int(fee) if fee == int(fee) else fee, 'active': s.get('active', True) is not False,
         'fields': [str(f) for f in s.get('fields', [])],
         'docs': [{'en': x.get('en', ''), 'hi': x.get('hi', ''), 'opt': bool(x.get('optional'))} for x in s.get('docs', [])]}
    if s.get('cat'): o['cat'] = s['cat']
    services.append(o)
if not services: errors.append('services is empty: add at least one service')
if errors:
    for m in warns: print('WARNING:', m)
    for m in errors: print('ERROR:', m)
    sys.exit('Fix client.json and run build.py again. Nothing was written.')

# ---------- colours (all shades are worked out from primary + accent + background) ----------
def rgb(h): return [int(h[i:i + 2], 16) for i in (1, 3, 5)]
def hexc(c): return '#' + ''.join(f'{max(0, min(255, round(v))):02x}' for v in c)
def mix(a, b, t): a, b = rgb(a), rgb(b); return hexc([a[i] * (1 - t) + b[i] * t for i in range(3)])
def lum(h): return sum(v * k for v, k in zip(rgb(h), (0.2126, 0.7152, 0.0722))) / 255
P, A, B = col['primary'].lower(), col['accent'].lower(), col['background'].lower()
TOK = {
    'PRIMARY': P, 'ACCENT': A, 'BG': B,
    'BG_D': mix(P, '#000000', .88), 'INK': mix(P, '#000000', .72), 'INK_D': mix(P, '#ffffff', .9),
    'MUT': mix(P, '#666666', .8), 'MUT_D': mix(P, '#bbbbbb', .85), 'CARD_D': mix(P, '#000000', .82),
    'LINE': mix(P, '#ffffff', .85), 'LINE_D': mix(P, '#222222', .75), 'LINE2': mix(P, '#ffffff', .78), 'LINE2_D': mix(P, '#333333', .7),
    'PRIMARY_D': mix(P, '#ffffff', .45), 'SOFT': mix(P, B, .9), 'SOFT_D': mix(P, '#111111', .8),
    'PRIMARY_DEEP': mix(P, '#000000', .7), 'TINT': mix(P, '#ffffff', .85),
    'ACCENT_INK': mix(A, '#000000', .85) if lum(A) > .45 else '#ffffff',
}
if lum(P) > .45: warns.append(f'colors.primary {P} is light: white text on it may be hard to read. Pick a darker colour.')
title = name + (' · ' + sub if sub else '')
TOK.update({'NAME': html.escape(name), 'SUB': html.escape(sub), 'LOGO': html.escape(logo), 'TITLE': html.escape(title)})
def fill(s):
    s = re.sub(r'%%([A-Z_0-9]+)%%', lambda m: TOK[m.group(1)], s)
    return s

# ---------- data handed to the pages ----------
shop = {'name': name, 'sub': sub, 'addr': str(S.get('address', '')).strip(), 'phone': phone, 'upi': upi, 'review': review,
        'hours': {'on': bool(H.get('showClosedMessage')), 'open': H.get('open', '10:00'), 'close': H.get('close', '19:00'),
                  'days': H.get('days', [1, 2, 3, 4, 5, 6]), 'msg': ''},
        'visits': {'on': bool(V.get('on')), 'slot': V.get('minutesPerVisit', 30), 'per': V.get('peoplePerSlot', 2), 'ahead': V.get('daysAhead', 7)}}
js = lambda o: json.dumps(o, ensure_ascii=False).replace('</', '<\\/')
B0 = {'name': name, 'sub': sub, 'logo': logo, 'idPrefix': prefix}
tag = lambda o: '<script>window.BRAND=' + js(o) + ';</script>'
brand, public_brand = tag({**B0, 'gcid': gcid, 'gacct': account if gcid else ''}), tag(B0)   # the public page does not carry the owner account

sys.path.insert(0, os.path.join(d, 'src')); import minify, pages
raw = r
r = lambda p: fill(raw(p)) if p == 'src/shell.html' else raw(p)   # feature styles are taken from the coloured shell
shell, core, mock, app = r('src/shell.html'), r('src/core.js'), r('src/mock.js'), fill(r('src/app.js'))
# smaller pages: comments and indentation are left out of the script and styles (the code itself is unchanged)
styles = lambda s: re.sub(r'(<style>)([\s\S]*?)(</style>)', lambda m: m.group(1) + '\n' + minify.css(m.group(2)) + m.group(3), s)
# The customer page leaves out the owner dashboard and loads forms, tracking, chat and the rest only when they are opened.
try:
    customer_app = subprocess.run(['node', os.path.join(d, 'src', 'compact.cjs')], input=pages.views(r, pages.customer(app)), text=True, encoding='utf-8', stdout=subprocess.PIPE, check=True).stdout
except (OSError, subprocess.CalledProcessError):
    sys.exit('Could not make the customer page. Install Node.js and run once: npm ci --ignore-scripts   then build again.')
owner_app = minify.js(pages.views(r, app))
embedded_app = minify.js(pages.views(r, app, embedded=True))
public_shell = styles(pages.customer_shell(shell)).replace('<!--QR-->', '').replace('<!--BRAND-->', public_brand)
shell = styles(shell).replace('<!--BRAND-->', brand)
shellq = shell.replace('<!--QR-->', '<script>\n' + r('src/vendor/qrcode.min.js') + '\n</script>')   # demo and the Google owner link
# website: loads src/vendor/qrcode.min.js only at the pay step. Reserve the viewport so the footer does not jump on startup.
tall = lambda s: s.replace('min-height:70vh" aria-busy="true"', 'min-height:100vh" aria-busy="true"')
shell, public_shell = tall(shell.replace('<!--QR-->', '')), tall(public_shell)
# Google search and WhatsApp/Facebook link previews (website only)
url = 'https://' + domain + '/' if domain else ''
DESC = title + ': Aadhaar, PAN, Jan Aadhaar, certificates, scholarship and exam forms. Send documents from your phone, sign online, pay by UPI and track your request. हिंदी और English.'
def seo(index):
    if not index: return '<meta name="robots" content="noindex">'
    e = html.escape
    t = [f'<meta name="description" content="{e(DESC)}">', f'<meta property="og:type" content="website">', f'<meta property="og:site_name" content="{e(title)}">', f'<meta property="og:title" content="{e(title)}">', f'<meta property="og:description" content="{e(DESC)}">', '<meta property="og:locale" content="hi_IN">', '<meta name="twitter:card" content="summary">']
    if url: t += [f'<link rel="canonical" href="{url}">', f'<meta property="og:url" content="{url}">', f'<meta property="og:image" content="{url}icon-512.png">', '<meta property="og:image:width" content="512">', '<meta property="og:image:height" content="512">']
    ld = {'@context': 'https://schema.org', '@type': 'LocalBusiness', 'name': title.replace(' · ', ' '), 'description': DESC}
    if url: ld.update({'url': url, 'image': url + 'icon-512.png'})
    if shop['addr']: ld['address'] = {'@type': 'PostalAddress', 'streetAddress': shop['addr'], 'addressCountry': 'IN'}
    if phone: ld['telephone'] = '+91' + phone[-10:]
    DN = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday']
    if shop['hours']['days']: ld['openingHoursSpecification'] = [{'@type': 'OpeningHoursSpecification', 'dayOfWeek': [DN[i] for i in shop['hours']['days'] if 0 <= i < 7], 'opens': shop['hours']['open'], 'closes': shop['hours']['close']}]
    t.append('<script type="application/ld+json" id="shopld">' + js(ld) + '</script>')
    return '\n'.join(t)
pwa = '<link rel="manifest" href="manifest.webmanifest">\n<link rel="apple-touch-icon" href="apple-touch-icon.png">\n<link rel="icon" type="image/png" sizes="96x96" href="favicon.png">'
seed = 'function seedServices() { return JSON.parse(JSON.stringify(CLIENT_SERVICES)); }'

# demo.html: runs fully in the browser, starts empty (no sample customers)
demo_cfg = ('const CLIENT_SHOP = ' + js(shop) + ', CLIENT_DEMO_PIN = ' + js(pin) + ', CLIENT_ID_PREFIX = ' + js(prefix) +
            ', CLIENT_SERVICES = ' + js(services) + ';\n' + seed)
demo = pages.fonts(shellq, './').replace('<!--SEO-->', seo(False)).replace('<!--PWA-->', pwa).replace('<!--MOCK-->', '<script>\n' + demo_cfg + '\n' + core + '\n' + mock + '\nwindow.MOCK = makeCore(mockDb().db);\n</script>').replace('<!--APP-->', embedded_app)
w('demo.html', demo)

# index.html: the real site on the shop's domain. Until the Google customer link is in client.json it is a copy of the demo.
if api:
    pub0 = {'shop': {k: shop[k] for k in ('name', 'sub', 'addr', 'phone', 'upi', 'hours', 'review', 'visits')},
            'services': [s for s in services if s['active']], 'updates': [], 'dates': []}
    # A saved copy of the live shop details and services (the getPublic reply). An exact match lets Google answer "unchanged" instead of sending it all again.
    if os.path.exists(os.path.join(d, 'src/pub-snapshot.json')):
        snap = json.loads(r('src/pub-snapshot.json'))
        if snap['shop']['name'] == name: pub0 = snap
        else: warns.append('src/pub-snapshot.json belongs to another shop, so it was not used. Delete it.')
    compact = json.dumps(pub0, ensure_ascii=False, separators=(',', ':'))
    version = hashlib.sha256(compact.encode()).hexdigest()
    catalogue = 'catalogue-' + version[:12] + '.json'
    w(catalogue, compact)   # keep older catalogue files: tabs that are still open may use them
    live = '<script>%swindow.API_URL=' + js(api) + ';window.PUB_VERSION=' + js(version) + ';window.PUB0=' + compact.replace('</', '<\\/').replace('%', '%%') + ';</script>'
    if not gcid: warns.append('google.signInClientId is empty, so owner login on the website is OFF (the Google owner link still works). See CLIENT-SETUP.md step 3B.')
    site = public_shell.replace('<!--PWA-->', '<link rel="alternate" type="application/json" href="./' + catalogue + '"><!--PWA-->')
    site = pages.landing(pages.fonts(site, './', localized=True), app).replace('<!--SEO-->', seo(True)).replace('<!--PWA-->', pwa).replace('<!--MOCK-->', live % '').replace('<!--APP-->', customer_app)
else:
    warns.append('google.customerLink is empty, so index.html is a PREVIEW (same as demo.html). Add the link and build again to go live.')
    site = demo
w('index.html', site)
# owner app page (/owner/): the same site, opened on the owner login, with the owner app icon and name.
# Phones (iPhone above all) take the app's start page from the page that was open when it was added, so the owner needs its own page.
if api:
    own_pwa = pwa.replace('href="manifest.webmanifest"', 'href="../owner.webmanifest"').replace('href="apple-touch-icon.png"', 'href="../owner-apple-touch-icon.png"').replace('href="favicon.png"', 'href="../owner-favicon.png"')
    own = pages.fonts(shell, '../', localized=True).replace('<!--SEO-->', '<meta name="robots" content="noindex">').replace('<!--PWA-->', own_pwa).replace('<!--MOCK-->', live % 'window.ROOT="../";window.OWNER_PAGE=1;if(!location.hash)history.replaceState(null,"","#owner");').replace('<!--APP-->', owner_app)
    own = re.sub(r'<title>[^<]*</title>', '<title>' + html.escape(name) + ' Owner</title>', own, count=1)
    w('owner/index.html', own)

# Google Apps Script files
w('apps-script/Index.html', pages.fonts(shellq, url or './').replace('<!--SEO-->', '').replace('<!--PWA-->', '').replace('<!--MOCK-->', '').replace('<!--APP-->', embedded_app))
w('apps-script/Core.gs', core)
w('apps-script/Config.gs', '/* Made by build.py from client.json. Do not edit here: edit client.json and build again. */\n'
  'const CLIENT = ' + json.dumps({'shop': shop, 'googleAccount': account, 'googleClientId': gcid, 'idPrefix': prefix, 'services': services}, ensure_ascii=False, indent=1) + ';\n' + seed.replace('CLIENT_SERVICES', 'CLIENT.services') + '\n')

# phone app files
w('manifest.webmanifest', json.dumps({
    'name': title.replace(' · ', ' '), 'short_name': name[:12], 'description': 'Government forms without the queue: send documents, check and sign, pay by UPI, book a visit.',
    'start_url': './', 'scope': './', 'display': 'standalone', 'background_color': B, 'theme_color': P,
    'icons': [{'src': 'icon-192.png', 'sizes': '192x192', 'type': 'image/png'}, {'src': 'icon-512.png', 'sizes': '512x512', 'type': 'image/png'},
              {'src': 'icon-maskable-512.png', 'sizes': '512x512', 'type': 'image/png', 'purpose': 'maskable'}]}, ensure_ascii=False, indent=2) + '\n')
# owner app (the owner page, added to the phone home screen, opens straight to the owner login)
w('owner.webmanifest', json.dumps({
    'id': './owner/', 'name': name + ' Owner', 'short_name': name + ' Owner', 'description': 'Owner dashboard: requests, documents, chats and visits.',
    'start_url': './owner/#owner', 'scope': './', 'display': 'standalone', 'background_color': B, 'theme_color': P,
    'icons': [{'src': 'owner-icon-192.png', 'sizes': '192x192', 'type': 'image/png'}, {'src': 'owner-icon-512.png', 'sizes': '512x512', 'type': 'image/png'},
              {'src': 'owner-icon-maskable-512.png', 'sizes': '512x512', 'type': 'image/png', 'purpose': 'maskable'}]}, ensure_ascii=False, indent=2) + '\n')
if domain: w('CNAME', domain + '\n')
elif os.path.exists(os.path.join(d, 'CNAME')): os.remove(os.path.join(d, 'CNAME'))

# app icons in the shop's colours (needs Pillow: pip install pillow)
try:
    from PIL import Image, ImageDraw
    # the owner app has the same picture on the accent colour, so both apps can be told apart on one phone
    def icon(size, pad, path, owner=False):
        bg, top = (A, P) if owner else (P, A)
        k = 4; N = size * k; im = Image.new('RGB', (N, N), bg); g = ImageDraw.Draw(im)
        u = N * (1 - 2 * pad) / 512; ox = oy = N * pad
        X = lambda v: ox + v * u
        g.rounded_rectangle([X(140), X(102), X(372), X(410)], radius=22 * u, fill='#ffffff')
        g.rounded_rectangle([X(140), X(102), X(372), X(164)], radius=22 * u, fill=top); g.rectangle([X(140), X(140), X(372), X(164)], fill=top)
        for y, x2 in ((208, 290), (244, 316), (282, 264)): g.rounded_rectangle([X(170), X(y - 8), X(x2), X(y + 8)], radius=8 * u, fill=TOK['TINT'])
        g.ellipse([X(270), X(308), X(352), X(390)], fill=P)
        g.line([(X(290), X(348)), (X(306), X(364)), (X(334), X(332))], fill='#ffffff', width=round(14 * u), joint='curve')
        im.resize((size, size), Image.LANCZOS).save(os.path.join(d, path), optimize=True)
    for pre in ('', 'owner-'):
        o = bool(pre)
        icon(192, 0, pre + 'icon-192.png', o); icon(512, 0, pre + 'icon-512.png', o); icon(512, .1, pre + 'icon-maskable-512.png', o); icon(180, 0, pre + 'apple-touch-icon.png', o); icon(96, 0, pre + 'favicon.png', o)
    # small one-colour picture Android shows in the status bar: only its shape is used
    im = Image.new('L', (384, 384), 0); g = ImageDraw.Draw(im)
    g.rounded_rectangle([84, 36, 300, 348], radius=24, fill=255)
    for y, x2 in ((108, 222), (160, 250)): g.rounded_rectangle([122, y - 10, x2, y + 10], radius=10, fill=0)
    g.line([(140, 256), (178, 294), (248, 214)], fill=0, width=30, joint='curve')
    im = im.resize((96, 96), Image.LANCZOS); b = Image.new('RGBA', (96, 96), (255, 255, 255, 0)); b.putalpha(im)
    os.makedirs(os.path.join(d, 'brand'), exist_ok=True); b.save(os.path.join(d, 'brand/badge.png'), optimize=True)
except ImportError:
    warns.append('Pillow is not installed, so the app icons were NOT recoloured. Run: pip install pillow   then build again.')

print('Built for', title, '| domain:', domain or '(none yet)', '| live Google link:', 'yes' if api else 'no (preview only)')
for m in warns: print('WARNING:', m)

# iPhone home screen name: fixed from each manifest's short_name (else iPhone uses the page title, which can show an unread count)
import json as _j
for _p, _m in (('index.html', 'manifest.webmanifest'), ('owner/index.html', 'owner.webmanifest')):
    _root = os.path.dirname(os.path.abspath(__file__)); _p = os.path.join(_root, _p); _m = os.path.join(_root, _m)
    if os.path.exists(_p) and os.path.exists(_m):
        _t = _j.load(open(_m, encoding='utf-8')).get('short_name', '')
        _h = open(_p, encoding='utf-8').read()
        if _t and 'apple-mobile-web-app-title' not in _h:
            _h = _h.replace('<link rel="manifest"', '<meta name="apple-mobile-web-app-title" content="' + _t.replace('&', '&amp;').replace('"', '&quot;') + '">\n<link rel="manifest"', 1)
            open(_p, 'w', encoding='utf-8').write(_h)
