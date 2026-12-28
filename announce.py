"""Optional announcements for Weather Warnings.

Each setting named "Announce <alert name>" (for example "Announce Tornado Warning") can hold:
  * a sentence, such as: There is a Tornado Warning at my house. The Alexa Devices plugin (2.1 or newer)
    says it on the Echo in the alexa_device setting (0 = All Devices). Start the sentence with [device 14]
    to use another Echo, and with [announce] for an announcement chime. {alert} stands for the alert's name.
    This needs no ISY access.
  * a node address, such as n021_75: the plugin sends that node On (a Virtual Button, a switch, ...).
    This needs "Allow Unrestricted ISY Access" ticked for this plugin.
  * alexa <message number> [device <number>]: Alexa Devices speaks its numbered "say" message (also needs ISY access).
Empty means no announcement for that alert.
The same alert is announced once when it first shows, and again every 12 hours while it stays active.
"""
import json
import os
import re
import tempfile
import time

import udi_interface

LOGGER = udi_interface.LOGGER

PREFIX = 'Announce '
ALEXA_SETTING = 'alexa_node'
DEVICE_SETTING = 'alexa_device'
SPOOL_DIR = '/var/tmp/eisy_speak'
SPOOL_WAIT = 120
REPEAT_SECONDS = 12 * 3600
SENT_FILE = 'buttons_pressed.json'
STARTER_ROWS = ('Tornado Warning', 'Severe Thunderstorm Warning', 'Winter Storm Warning',
                'Winter Weather Advisory', 'Blizzard Warning', 'Flash Flood Warning', 'High Wind Warning')
ALEXA = re.compile(r'^alexa\s+(?:(speak|announce)\s+)?(\d+)(?:\s+device\s+(\d+))?$', re.I)
ADDRESS = re.compile(r'^(?=.*[0-9_])[A-Za-z0-9_]+$')  # one word with a digit or underscore, like n021_75

NEED_ACCESS = ('Announcements are switched on in the settings, but this plugin is not allowed to reach the eisy. '
               'Open this plugin\'s configuration page in eisy-ui, tick <b>Allow Unrestricted ISY Access</b>, '
               'Save, then restart the plugin. If you do not want announcements, leave every Announce line empty.')
NO_PICKUP = ('A spoken announcement was not picked up. Spoken announcements need the Alexa Devices plugin, '
             'version 2.1 or newer, installed and signed in to Amazon.')
NEED_ALEXA = ('An Announce line uses Alexa, but the <b>alexa_node</b> setting is empty. Put the address of the '
              'Announcements node of the Alexa Devices plugin there (it looks like n057_say).')


def starter_rows():
    """Empty settings rows that show up on the configuration page."""
    rows = {PREFIX + name: '' for name in STARTER_ROWS}
    rows[ALEXA_SETTING] = ''
    rows[DEVICE_SETTING] = ''
    return rows


def wanted(params):
    return {k[len(PREFIX):]: str(v).strip() for k, v in (params or {}).items()
            if k.startswith(PREFIX) and str(v).strip()}


def kind(value):
    """'alexa' (numbered message), 'node' (a button address) or 'say' (a sentence)."""
    if ALEXA.match(value):
        return 'alexa'
    if ADDRESS.match(value):
        return 'node'
    return 'say'


def sentence(value, default_device, alert_name=''):
    """(text, device, announce) from a sentence line. Bracket words at the front choose the Echo or a chime."""
    device, announce = default_device, False
    while True:
        m = re.match(r'^\s*\[([^\]]*)\]\s*(.*)$', value, re.S)
        if not m:
            break
        word = m.group(1).strip().lower()
        d = re.match(r'^device\s+(\d+)$', word)
        if d:
            device = int(d.group(1))
        elif word == 'announce':
            announce = True
        value = m.group(2)
    return value.replace('{alert}', alert_name).strip(), device, announce


def drop_request(text, device, announce, key, folder=None):
    """Hand a sentence to the Alexa Devices plugin through the shared folder."""
    folder = folder or SPOOL_DIR
    os.makedirs(folder, exist_ok=True)
    try:
        os.chmod(folder, 0o777)
    except OSError:
        pass
    safe = re.sub(r'[^A-Za-z0-9]', '', str(key))[-20:] or 'x'
    final = os.path.join(folder, 'ww_%d_%s.json' % (time.time() * 1000, safe))
    handle, temp = tempfile.mkstemp(prefix='.ww_', dir=folder)
    with os.fdopen(handle, 'w') as f:
        json.dump({'text': text, 'device': device, 'announce': announce, 'ts': time.time()}, f)
    os.chmod(temp, 0o666)
    os.rename(temp, final)
    return final


def unpicked(folder=None, now=None):
    """True (and the old files are removed) when one of our requests sat unread too long."""
    folder = folder or SPOOL_DIR
    now = now or time.time()
    late = False
    try:
        for name in os.listdir(folder):
            path = os.path.join(folder, name)
            if name.startswith('ww_') and now - os.path.getmtime(path) > SPOOL_WAIT:
                late = True
                os.unlink(path)
    except OSError:
        pass
    return late


def steps(value, alexa_node):
    """The commands a setting value stands for: a list of (node, command, parameter). None if it makes no sense."""
    m = ALEXA.match(value)
    if m:
        if not alexa_node:
            return None
        how = (m.group(1) or 'speak').upper()
        return [(alexa_node, 'SETDEV', m.group(3) or '0'), (alexa_node, how, m.group(2))]
    if ADDRESS.match(value):
        return [(value, 'DON', None)]
    return None


def to_int(text, fallback=0):
    try:
        return max(0, int(str(text).strip()))
    except ValueError:
        return fallback


def _isy(ctl):
    isy = getattr(ctl, '_announce_isy', None)
    if isy is None:
        isy = ctl._announce_isy = udi_interface.ISY(ctl.poly)
    return isy


def _send(isy, node, command, parameter):
    path = '/rest/nodes/%s/cmd/%s' % (node, command)
    if parameter is not None:
        path += '/%s' % parameter
    out = isy.cmd(path)
    return bool(out) and 'succeeded="true"' in out


def run(ctl, value, alexa_node, alert):
    """Do what one Announce line says for one alert. True when it was handed on."""
    if kind(value) == 'say':
        text, device, announce = sentence(value, to_int((getattr(ctl, '_params', None) or {}).get(DEVICE_SETTING, '')),
                                          alert.get('event', ''))
        if not text:
            return False
        try:
            drop_request(text, device, announce, alert.get('key', ''))
        except OSError as ex:
            LOGGER.warning('Weather Warnings: could not hand the announcement to Alexa: %s', ex)
            return False
        LOGGER.warning('Weather Warnings: asked Alexa Devices to speak for %s', alert.get('event'))
        return True
    plan = steps(value, alexa_node)
    if not plan:
        if not ALEXA.match(value):  # an Alexa line without alexa_node already has its own notice
            LOGGER.warning('Weather Warnings: Announce line "%s" is not understood', value)
        return False
    isy = _isy(ctl)
    for number, (node, command, parameter) in enumerate(plan):
        if number:
            time.sleep(1.5)
        if not _send(isy, node, command, parameter):
            LOGGER.warning('Weather Warnings: announcement %s %s did not work', node, command)
            return False
    LOGGER.warning('Weather Warnings: announced with %s', value)
    return True


_EXT = []


def local_extension():
    """Optional local_extension.py next to this file, for one install's own button timing.
    It may define due(last, now, alert, folder) -> bool, ran(alert, folder) and done(live_keys, folder).
    No file: nothing changes. A broken file is ignored."""
    if not _EXT:
        mod = None
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'local_extension.py')
        if os.path.exists(path):
            try:
                import importlib.util
                spec = importlib.util.spec_from_file_location('ww_local_extension', path)
                mod = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(mod)
            except Exception as ex:
                LOGGER.warning('Weather Warnings: local_extension.py ignored: %s', ex)
                mod = None
        _EXT.append(mod)
    return _EXT[0]


def _ext_call(name, default, *args):
    ext = local_extension()
    fn = getattr(ext, name, None) if ext else None
    if not fn:
        return default
    try:
        return fn(*args)
    except Exception as ex:
        LOGGER.warning('Weather Warnings: local_extension %s failed: %s', name, ex)
        return default


def after_draw(ctl, alerts):
    """Called after every redraw. Never raises."""
    ctl._announce_notice = ''
    params = getattr(ctl, '_params', None) or {}
    lines = wanted(params)
    if not lines:
        return
    alexa_node = str(params.get(ALEXA_SETTING, '')).strip()
    kinds = {kind(v) for v in lines.values()}
    if 'alexa' in kinds and not alexa_node:
        ctl._announce_notice = NEED_ALEXA
    needs_isy = bool(kinds & {'node', 'alexa'})
    isy = None
    if needs_isy:
        isy = _isy(ctl)
        if isy.unauthorized:
            ctl._announce_notice = NEED_ACCESS
    if 'say' in kinds and unpicked():
        ctl._announce_notice = (ctl._announce_notice + '<br><br>' if ctl._announce_notice else '') + NO_PICKUP
    path = os.path.join(ctl.persist_dir, SENT_FILE)
    try:
        with open(path) as f:
            sent = json.load(f)
    except (OSError, ValueError):
        sent = {}
    now = time.time()
    live = set()
    changed = False
    for a in alerts:
        if a.get('key') == 'TEST':
            continue
        value = lines.get(a.get('event'))
        if not value:
            continue
        live.add(a['key'])
        if kind(value) != 'say' and (isy is None or isy.unauthorized or not isy.valid):
            continue  # buttons need ISY access; try again at the next refresh
        last = sent.get(a['key'])
        is_due = last is None or now - last >= REPEAT_SECONDS
        if kind(value) == 'node':
            is_due = _ext_call('due', is_due, last, now, a, ctl.persist_dir)
        if is_due:
            if run(ctl, value, alexa_node, a):
                sent[a['key']] = now
                changed = True
                if kind(value) == 'node':
                    _ext_call('ran', None, a, ctl.persist_dir)
    _ext_call('done', None, live, ctl.persist_dir)
    for key in [k for k in sent if k not in live]:
        del sent[key]
        changed = True
    if changed:
        try:
            with open(path, 'w') as f:
                json.dump(sent, f)
        except OSError as ex:
            LOGGER.warning('Weather Warnings: %s', ex)
