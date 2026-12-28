"""Extra Weather Warnings alerts. alert_skip names: weather data, warnings ended.
weather_group sends them to another UD Mobile group than alert_group. data_hours (default 3) = how long the National
Weather Service can be unreachable before you are told. The warning messages themselves are unchanged."""
import json
import logging
import os
import time

LOGGER = logging.getLogger('udi_interface')
DAY = 86400


def skipped(p, name):
    return name in [x.strip().lower() for x in str(p.get('alert_skip', '')).split(',') if x.strip()]


def settings(ctl):
    p = dict(getattr(ctl, '_params', {}) or {})
    try:
        with open(os.path.join(ctl.persist_dir, 'phone_local.json'), 'r', encoding='utf-8') as f:
            p.update(json.load(f))
    except (OSError, ValueError, TypeError):
        pass
    return p


def _tell(ctl, p, title, words):
    import phone_alerts
    import say_alerts
    spoken = say_alerts.say(ctl, p, 'Weather Warnings', '%s. %s' % (title, words))
    group = str(p.get('weather_group', '')).strip() or str(p.get('alert_group', '')).strip()
    sent = phone_alerts.send(ctl, title, words, dict(p, alert_group=group)) if phone_alerts.enabled(p) else False
    return bool(sent or spoken)


def _load(ctl):
    path = os.path.join(ctl.persist_dir, 'ww_alert_state.json')
    try:
        with open(path, 'r', encoding='utf-8') as f:
            return path, json.load(f)
    except Exception:
        return path, {}


def _save(path, state):
    try:
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(state, f)
    except OSError as ex:
        LOGGER.warning('Weather Warnings: could not save alert state: %s', ex)


def fetched(ctl, ok, now=None):
    """Call after every read of the National Weather Service. Data stopped after data_hours, and back."""
    p = settings(ctl)
    now = now or time.time()
    path, state = _load(ctl)
    try:
        hours = float(str(p.get('data_hours', '')).strip() or 3)
    except ValueError:
        hours = 3.0
    changed = False
    if ok:
        state['last_ok'] = now
        if state.get('bad_since'):
            state.pop('bad_since', None)
            if state.pop('data_sent', None) and not skipped(p, 'weather data'):
                _tell(ctl, p, 'Weather data is back', 'Weather Warnings can read the National Weather Service again.')
        changed = True
    else:
        since = state.setdefault('bad_since', now)
        if not state.get('data_sent') and now - since >= hours * 3600:
            state['data_sent'] = True
            if not skipped(p, 'weather data'):
                _tell(ctl, p, 'Weather data stopped', 'Weather Warnings could not reach the National Weather Service for %d hours, so new warnings may be missed.' % int((now - since) // 3600))
        changed = True
    if changed:
        _save(path, state)
    try:
        last = state.get('last_ok')
        ctl.setDriver('GV1', min(100000, int((now - last) // 60)) if last else 0)
    except Exception:
        pass


def after_draw(ctl, alerts, now=None):
    """Counts the alerts of the last 24 hours, the minutes until all clear, and says when the last warning ends."""
    p = settings(ctl)
    now = now or time.time()
    path, state = _load(ctl)
    real = [a for a in alerts if a.get('key') != 'TEST']
    seen = {k: v for k, v in state.get('seen', {}).items() if now - v[0] < DAY}
    for a in real:
        seen.setdefault(a['key'], [now, a['event']])
    state['seen'] = seen
    home = ctl._nodes['home']
    home.setDriver('GV12', len(seen))
    ends = [a['ends'] for a in real if a.get('ends')]
    home.setDriver('GV13', min(100000, max(0, int((max(ends) - now) // 60))) if ends else 0)
    warn = any(a['level'] == 4 for a in real)
    if warn:
        state['warn_on'] = True
    elif state.get('warn_on'):
        state['warn_on'] = False
        if not skipped(p, 'warnings ended'):
            _tell(ctl, p, 'Warnings have ended', 'There are no more warnings for your home.')
    _save(path, state)


def report_body(ctl):
    now = time.time()
    path, state = _load(ctl)
    seen = [v[1] for v in state.get('seen', {}).values() if now - v[0] < DAY]
    names = ', '.join(sorted(set(seen))[:6]) if seen else 'none'
    top = ''
    try:
        top = ctl._nodes['home'].getDriver('GV10')
    except Exception:
        pass
    return 'Weather Warnings. Alerts in the last 24 hours: %s.' % names
