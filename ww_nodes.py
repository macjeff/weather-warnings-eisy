"""Weather Warnings: api.weather.gov reader and nodes."""
import html
import json
import os
import re
import threading
import time
import urllib.parse
import urllib.request
from datetime import datetime

import udi_interface

import wordbook

LOGGER = udi_interface.LOGGER
API = 'https://api.weather.gov'
ZIP_URL = 'https://api.zippopotam.us/us/%s'
ADDRESS_URL = ('https://geocoding.geo.census.gov/geocoder/locations/onelineaddress'
               '?benchmark=Public_AR_Current&format=json&address=%s')
AGENT = 'eisy-weather-warnings'
SLOTS = 5
CHUNK = 220
LEVEL_WORD = ['Clear', 'Statement', 'Advisory', 'Watch', 'Warning']
SEVERITY = ['Unknown', 'Minor', 'Moderate', 'Severe', 'Extreme']
URGENCY = ['Unknown', 'Past', 'Future', 'Expected', 'Immediate']
CERTAINTY = ['Unknown', 'Unlikely', 'Possible', 'Likely', 'Observed']
HAZARDS = [('GV2', ('Tornado',)), ('GV3', ('Thunderstorm',)), ('GV4', ('Flood',)),
           ('GV5', ('Winter', 'Blizzard', 'Ice Storm', 'Snow')), ('GV6', ('Wind',)), ('GV7', ('Heat',)),
           ('GV8', ('Cold', 'Freeze', 'Frost')), ('GV9', ('Hurricane', 'Tropical', 'Storm Surge', 'Typhoon'))]
LOOKALIKE = str.maketrans({'!': '\u01c3', '#': '\u266f', '=': '\uff1d', '"': "'", '<': '(', '>': ')', '&': '+'})
LOCK = threading.RLock()


def fetch(url, timeout=20):
    req = urllib.request.Request(url, headers={'User-Agent': AGENT, 'Accept': 'application/geo+json, application/json'})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read(4000000).decode('utf-8', 'replace'))


def when(value):
    try:
        return datetime.fromisoformat(str(value).replace('Z', '+00:00')).timestamp()
    except ValueError:
        return None


def clean(text):
    return re.sub(r'\s+', ' ', str(text or '')).strip()


def level_of(event):
    for word, level in (('Warning', 4), ('Emergency', 4), ('Immediate', 4), ('Watch', 3), ('Advisory', 2)):
        if event.endswith(word):
            return level
    return 1


def family(event):
    base = re.sub(r' (Warning|Watch|Advisory|Statement)$', '', event)
    return 'Winter Storm' if base == 'Winter Weather' else base


def wanted(params, event):
    value = params.get(event)
    if value is None:
        return False
    return str(value).strip().lower() in ('yes', 'y', 'true', 'on', '1')


def parse(data, params, now):
    out = []
    for f in data['features']:
        p = f.get('properties') or {}
        event = str(p.get('event') or '')
        if p.get('status') != 'Actual' or p.get('messageType') == 'Cancel' or not wanted(params, event):
            continue
        ends = when(p.get('ends')) or when(p.get('expires'))
        if ends and ends < now:
            continue
        vtec = (p.get('parameters') or {}).get('VTEC') or []
        m = re.search(r'\.([A-Z]{4})\.([A-Z]{2})\.([A-Z])\.(\d{4})\.', vtec[0]) if vtec else None
        out.append({'key': '.'.join(m.groups()) if m else str(p.get('id') or f.get('id')), 'event': event,
                    'level': level_of(event), 'ends': ends, 'sent': when(p.get('sent')) or 0,
                    'severity': SEVERITY.index(p['severity']) if p.get('severity') in SEVERITY else 0,
                    'urgency': URGENCY.index(p['urgency']) if p.get('urgency') in URGENCY else 0,
                    'certainty': CERTAINTY.index(p['certainty']) if p.get('certainty') in CERTAINTY else 0,
                    'headline': clean(p.get('headline')), 'area': clean(p.get('areaDesc')),
                    'description': str(p.get('description') or ''), 'instruction': str(p.get('instruction') or '')})
    return out


def reduce_alerts(alerts):
    """One per alert name (the newest), and a higher level replaces a lower one of the same hazard."""
    newest = {}
    for a in sorted(alerts, key=lambda a: a['sent']):
        newest[a['key']] = a
    named = {}
    for a in sorted(newest.values(), key=lambda a: a['sent']):
        named[a['event']] = a
    items = list(named.values())
    top = {}
    for a in items:
        top[family(a['event'])] = max(top.get(family(a['event']), 0), a['level'])
    items = [a for a in items if a['level'] >= top[family(a['event'])]]
    items.sort(key=lambda a: (-a['level'], -a['severity'], a['event'], a['sent']))
    return items


def hazard_level(alerts, words):
    best = 0
    for a in alerts:
        if any(w in a['event'] for w in words):
            best = max(best, a['level'] - 1)
    return best


class Home(udi_interface.Node):
    id = 'home'
    drivers = [{'driver': 'ST', 'value': 0, 'uom': 25, 'name': 'Level'},
               {'driver': 'GV1', 'value': 0, 'uom': 56, 'name': 'Active Alerts'}] + [
        {'driver': d, 'value': 0, 'uom': 25, 'name': n} for d, n in (
            ('GV2', 'Tornado'), ('GV3', 'Thunderstorm'), ('GV4', 'Flood'), ('GV5', 'Winter'), ('GV6', 'Wind'),
            ('GV7', 'Heat'), ('GV8', 'Cold and Frost'), ('GV9', 'Hurricane and Tropical'),
            ('GV10', 'Top Alert'))] + [
        {'driver': 'GV12', 'value': 0, 'uom': 56, 'name': 'Alerts Last 24 Hours'},
        {'driver': 'GV13', 'value': 0, 'uom': 45, 'name': 'Minutes Until All Clear'}]
    commands = {}


class Alert(udi_interface.Node):
    id = 'alert'
    drivers = [{'driver': 'ST', 'value': 0, 'uom': 25, 'name': 'Level'},
               {'driver': 'GV1', 'value': 0, 'uom': 25, 'name': 'Severity'},
               {'driver': 'GV2', 'value': 0, 'uom': 25, 'name': 'Urgency'},
               {'driver': 'GV3', 'value': 0, 'uom': 25, 'name': 'Certainty'},
               {'driver': 'GV4', 'value': 0, 'uom': 45, 'name': 'Minutes Left'}] + [
        {'driver': d, 'value': 0, 'uom': 25, 'name': n} for d, n in (
            ('GV5', 'Headline'), ('GV6', 'Area'), ('GV7', 'Details 1'), ('GV8', 'Details 2'),
            ('GV9', 'Details 3'), ('GV10', 'What To Do'), ('GV11', 'Alert'), ('GV12', 'Area 2'),
            ('GV13', 'Details 4'), ('GV14', 'Details 5'), ('GV15', 'Details 6'))]
    commands = {}


def put_text(node, driver, text):
    wordbook.show(node, driver, 'ww_text', clean(text).translate(LOOKALIKE))

AREA_BOXES = ('GV6', 'GV12')
DETAIL_BOXES = ('GV7', 'GV8', 'GV9', 'GV13', 'GV14', 'GV15')
TEXT_BOXES = ('GV11', 'GV5', 'GV10') + AREA_BOXES + DETAIL_BOXES
MORE = ' ... (rest is on the plugin page)'


def pieces(text, count, size=CHUNK):
    """Cut text into at most count boxes of size characters, between words."""
    text, out = clean(text), []
    while text and len(out) < count:
        if len(text) <= size:
            out.append(text)
            text = ''
            break
        cut = text.rfind(' ', 0, size + 1)
        cut = cut if cut > 0 else size
        out.append(text[:cut])
        text = text[cut:].lstrip()
    if text and out:
        last = out[-1][:size - len(MORE)]
        out[-1] = (last[:last.rfind(' ')] if ' ' in last else last) + MORE
    return out + [''] * (count - len(out))


def box_texts(a):
    """The words for every text box of one alert (all empty when there is none)."""
    if a is None:
        return {d: '' for d in TEXT_BOXES}
    out = {'GV11': a['event'], 'GV5': a['headline'], 'GV10': pieces(a['instruction'], 1)[0]}
    out.update(zip(AREA_BOXES, pieces(a['area'], len(AREA_BOXES))))
    out.update(zip(DETAIL_BOXES, pieces(a['description'], len(DETAIL_BOXES))))
    return out


def show_alert(node, a, now):
    if a is None:
        node.setDriver('ST', 0, text=LEVEL_WORD[0])
        for d in ('GV1', 'GV2', 'GV3', 'GV4'):
            node.setDriver(d, 0)
    else:
        node.setDriver('ST', a['level'], text=a['event'])
        node.setDriver('GV1', a['severity'])
        node.setDriver('GV2', a['urgency'])
        node.setDriver('GV3', a['certainty'])
        node.setDriver('GV4', max(0, int((a['ends'] - now) // 60)) if a['ends'] else 0)
    texts = box_texts(a)
    for d in TEXT_BOXES:
        put_text(node, d, texts[d])


def set_notices(ctl, message, alerts):
    wanted_now = {}
    if message:
        wanted_now['ww'] = message
    if getattr(ctl, '_announce_notice', ''):
        wanted_now['announce'] = ctl._announce_notice
    params = getattr(ctl, '_params', {}) or {}
    if str(params.get('full_text_on_dashboard', 'yes')).strip().lower() not in ('no', 'false', '0'):
        for i, a in enumerate(alerts[:SLOTS]):
            parts = [a['headline'] or a['event'], a['area'], a['description'], a['instruction']]
            body = '<br><br>'.join(html.escape(x).replace('\n', '<br>') for x in parts[1:] if x)
            wanted_now['alert%d' % (i + 1)] = '<b>%s</b><br>%s' % (html.escape(parts[0]), body)
    if not str((getattr(ctl, '_params', {}) or {}).get('address') or '').strip():
        wanted_now['address'] = '<b>Weather Warnings: type in your street address</b><br>Open Configuration, type your street address in <b>address</b> (for example 100 Main St, Springfield, IL) and press Save Changes. This message goes away when you do.'
    if wanted_now == ctl._notices:
        return
    ctl._notices = wanted_now
    try:
        ctl.poly.Notices.clear()
        for k, v in wanted_now.items():
            ctl.poly.Notices[k] = v
    except Exception as ex:
        LOGGER.warning('Weather Warnings: notice failed: %s', ex)


def test_alert(now):
    return {'key': 'TEST', 'event': 'Tornado Warning', 'level': 4, 'ends': now + 300, 'sent': now, 'severity': 4,
            'urgency': 4, 'certainty': 4, 'headline': 'TEST: this is not a real warning', 'area': 'TEST area',
            'description': 'TEST only. No tornado has been reported.', 'instruction': 'TEST only. Nothing to do.'}


def draw(ctl):
    if not getattr(ctl, '_ready', False):
        return
    with LOCK:
        now = time.time()
        testing = now < ctl._test_until
        if ctl._alerts is None and not testing:
            set_notices(ctl, ctl._message, [])
            return
        alerts = [a for a in (ctl._alerts or []) if not a['ends'] or a['ends'] > now]
        if testing:
            alerts = [test_alert(now)] + alerts
        home = ctl._nodes['home']
        if alerts:
            top = alerts[0]
            home.setDriver('ST', top['level'], text=('TEST: ' if top['key'] == 'TEST' else '') + top['event'])
        else:
            home.setDriver('ST', 0, text=LEVEL_WORD[0])
        home.setDriver('GV1', len(alerts))
        put_text(home, 'GV10', ('TEST: ' if alerts[0]['key'] == 'TEST' else '') + alerts[0]['event'] if alerts else '')
        for driver, words in HAZARDS:
            home.setDriver(driver, hazard_level(alerts, words))
        wordbook.prime(home.poly, 'ww_text', [clean(t).translate(LOOKALIKE) for a in alerts[:SLOTS]
                                             for t in box_texts(a).values()])
        for i in range(SLOTS):
            show_alert(ctl._nodes['alert%d' % (i + 1)], alerts[i] if i < len(alerts) else None, now)
        try:
            import announce as announce_ext
            announce_ext.after_draw(ctl, alerts)
        except Exception as ex:
            LOGGER.warning('Weather Warnings: announcements: %s', ex)
        set_notices(ctl, ctl._message, alerts)
        announce(ctl, home, alerts)
        try:
            import ww_alerts
            ww_alerts.after_draw(ctl, alerts, now)
        except Exception as ex:
            LOGGER.warning('Weather Warnings: extra alerts failed: %s', ex)


def announce(ctl, home, alerts):
    """On for each new warning; Off once no warning is left."""
    path = os.path.join(ctl.persist_dir, 'seen.json')
    try:
        with open(path) as f:
            state = json.load(f)
    except (OSError, ValueError):
        state = {'keys': [], 'on': False}
    before = json.dumps(state, sort_keys=True)
    warnings = [a['key'] for a in alerts if a['level'] == 4]
    if 'TEST' not in warnings:
        state['keys'] = [k for k in state['keys'] if k != 'TEST']
    if any(k not in state['keys'] for k in warnings):
        home.reportCmd('DON')
        state['on'] = True
    elif not warnings and state['on']:
        home.reportCmd('DOF')
        state['on'] = False
    state['keys'] = (state['keys'] + [k for k in warnings if k not in state['keys']])[-200:]
    if json.dumps(state, sort_keys=True) != before:
        try:
            with open(path, 'w') as f:
                json.dump(state, f)
        except OSError as ex:
            LOGGER.warning('Weather Warnings: %s', ex)


def refresh_switch(ctl):
    """Developer-only node reload: 0 = delete now, 2 = add fresh, 1 or no file = nothing."""
    path = os.path.join(ctl.persist_dir, 'dev_node_refresh.json')
    try:
        with open(path) as f:
            state = json.load(f).get('node_refresh', 1)
    except (OSError, ValueError):
        state = None
    skip = False
    new = state
    if state == 0:
        for addr in ['home'] + ['alert%d' % (i + 1) for i in range(SLOTS)]:
            ctl.poly.delNode(addr)
        new, skip = 2, True
    elif state == 2 or state is None:
        new = 1
    if new != state:
        try:
            with open(path, 'w') as f:
                json.dump({'node_refresh': new}, f)
        except OSError as ex:
            LOGGER.warning('Weather Warnings: %s', ex)
    return skip


def setup(ctl):
    ctl._fails = 0
    ctl._test_until = 0
    ctl._alerts = None
    ctl._message = ''
    ctl._notices = None
    ctl._place = None
    ctl._busy = False
    ctl._nodes = {}
    if refresh_switch(ctl):
        return
    ctl._nodes['home'] = Home(ctl.poly, ctl.address, 'home', 'Weather Summary')
    for i in range(SLOTS):
        addr = 'alert%d' % (i + 1)
        ctl._nodes[addr] = Alert(ctl.poly, ctl.address, addr, 'Weather Alert %d' % (i + 1))
    for node in ctl._nodes.values():
        ctl.poly.addNode(node)
    time.sleep(3)
    ctl._ready = True


def find_address(persist_dir, address):
    """Position and state of a street address (US Census), remembered once found."""
    path = os.path.join(persist_dir, 'address.json')
    try:
        with open(path) as f:
            place = json.load(f)
    except (OSError, ValueError):
        place = {}
    if place.get('address') != address:
        reply = fetch(ADDRESS_URL % urllib.parse.quote(address))
        matches = reply['result']['addressMatches']
        if not matches:
            return None
        found = matches[0]
        place = {'address': address, 'lat': round(float(found['coordinates']['y']), 4),
                 'lon': round(float(found['coordinates']['x']), 4), 'state': found['addressComponents']['state']}
        os.makedirs(persist_dir, exist_ok=True)
        with open(path, 'w') as f:
            json.dump(place, f)
    return place


def try_address(persist_dir, params):
    """(address, place or None, what went wrong)"""
    address = ' '.join(str(params.get('address') or '').split())
    if not address:
        return address, None, ''
    try:
        place = find_address(persist_dir, address)
        return address, place, '' if place else 'was not found'
    except Exception as ex:
        LOGGER.warning('Weather Warnings: address lookup failed: %s', type(ex).__name__)
        return address, None, 'could not be looked up'


def location(ctl, params):
    ctl._warn = ''
    lat, lon = str(params.get('latitude') or '').strip(), str(params.get('longitude') or '').strip()
    if lat or lon:
        try:
            return ('%.4f' % float(lat), '%.4f' % float(lon))
        except ValueError:
            raise ValueError('latitude and longitude must both be numbers')
    zip_code = str(params.get('zip_code') or '').strip()[:5]
    here = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'persist')
    address, found, why = try_address(here, params)
    if found:
        return ('%.4f' % found['lat'], '%.4f' % found['lon'])
    if not re.fullmatch(r'\d{5}', zip_code):
        if address:
            raise ValueError('your address %s; check it or enter a zip_code' % why)
        raise ValueError('enter your address or 5 digit zip_code in the settings')
    if address:
        ctl._warn = 'Weather Warnings: your address %s, so the ZIP code is being used. Include street, town and state.' % why
    place = fetch(ZIP_URL % zip_code)['places'][0]
    return ('%.4f' % float(place['latitude']), '%.4f' % float(place['longitude']))


def query_url(ctl, params):
    wanted_key = tuple(str(params.get(k) or '').strip() for k in ('zip_code', 'latitude', 'longitude', 'area', 'address'))
    if ctl._place and ctl._place[0] == wanted_key:
        return ctl._place[1]
    ctl._place = None
    ctl._alerts = None
    lat, lon = location(ctl, params)
    if wanted_key[3].lower() in ('zip', 'point'):
        url = '%s/alerts/active?point=%s,%s' % (API, lat, lon)
    else:
        props = fetch('%s/points/%s,%s' % (API, lat, lon))['properties']
        zones = sorted(set(str(props[k]).rsplit('/', 1)[-1] for k in ('forecastZone', 'county', 'fireWeatherZone') if props.get(k)))
        url = '%s/alerts/active?zone=%s' % (API, ','.join(zones))
    # after a failed lookup, try the address again next time
    if 'could not be looked up' not in ctl._warn:
        ctl._place = (wanted_key, url)
    return url


def refresh_now(ctl):
    if not getattr(ctl, '_ready', False) or ctl._busy:
        return
    ctl._busy = True
    try:
        params = getattr(ctl, '_params', {}) or {}
        try:
            alerts = reduce_alerts(parse(fetch(query_url(ctl, params)), params, time.time()))
        except Exception as ex:
            ctl._fails += 1
            try:
                import ww_alerts
                ww_alerts.fetched(ctl, False)
            except Exception as ex2:
                LOGGER.warning('Weather Warnings: extra alerts failed: %s', ex2)
            if ctl._fails == 1:
                LOGGER.warning('Weather Warnings: cannot read: %s', ex)
            ctl.setDriver('ST', 0)
            if isinstance(ex, ValueError) and ctl._place is None:
                ctl._message = 'Weather Warnings cannot find your location: %s.' % ex
            elif ctl._fails >= 10:
                ctl._message = 'Weather Warnings has not reached the National Weather Service for a while. Alerts may be out of date.'
            draw(ctl)
            return
        ctl._fails = 0
        try:
            import ww_alerts
            ww_alerts.fetched(ctl, True)
        except Exception as ex2:
            LOGGER.warning('Weather Warnings: extra alerts failed: %s', ex2)
        ctl._message = getattr(ctl, '_warn', '')
        ctl._alerts = alerts
        ctl.setDriver('ST', 1)
        draw(ctl)
    finally:
        ctl._busy = False
