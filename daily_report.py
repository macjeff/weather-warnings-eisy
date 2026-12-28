"""Daily report: one UD Mobile and/or spoken message at a time of day.
Off until the setting report_time is filled in (for example 7:00 AM or 07:00). report_group sends it
to another UD Mobile group than alert_group."""
import json
import logging
import os
import re
import threading
import time

LOGGER = logging.getLogger('udi_interface')
WARMUP = 240
LATE = 90
DIRS = ('', 'North', 'Northeast', 'East', 'Southeast', 'South', 'Southwest', 'West', 'Northwest')


def parse_time(value):
    m = re.match(r'^\s*(\d{1,2})(?::(\d{2}))?\s*(am|pm)?\s*$', str(value or '').lower())
    if not m:
        return None
    hour, minute, half = int(m.group(1)), int(m.group(2) or 0), m.group(3)
    if half == 'pm' and hour < 12:
        hour += 12
    if half == 'am' and hour == 12:
        hour = 0
    if hour > 23 or minute > 59:
        return None
    return hour, minute


def body(ctl):
    import ww_alerts
    return ww_alerts.report_body(ctl)


DAYS = ('monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday')


def day_ok(p, now):
    want = str(p.get('report_day', '')).strip().lower()
    return not want or want[:3] == DAYS[now.tm_wday][:3]


def _mine(ctl):
    import ww_alerts
    return ww_alerts.settings(ctl)


def send_now(ctl, p):
    import phone_alerts
    import say_alerts
    words = body(ctl)
    if not words:
        return False
    sent = False
    if phone_alerts.enabled(p):
        group = str(p.get('report_group', '')).strip() or str(p.get('alert_group', '')).strip()
        sent = phone_alerts.send(ctl, 'Weather Warnings', words, dict(p, alert_group=group)) or sent
    if say_alerts.enabled(p):
        sent = say_alerts.say(ctl, p, 'Weather Warnings', words) or sent
    return sent


def _run(ctl):
    path = os.path.join(ctl.persist_dir, 'report_state.json')
    try:
        with open(path, 'r', encoding='utf-8') as f:
            state = json.load(f)
    except Exception:
        state = {}
    time.sleep(WARMUP)
    while True:
        try:
            p = _mine(ctl)
            at = parse_time(p.get('report_time'))
            now = time.localtime()
            today = time.strftime('%Y-%m-%d', now)
            if at and state.get('day') != today and day_ok(p, now):
                late = (now.tm_hour * 60 + now.tm_min) - (at[0] * 60 + at[1])
                if 0 <= late <= LATE and send_now(ctl, p):
                    state['day'] = today
                    with open(path, 'w', encoding='utf-8') as f:
                        json.dump(state, f)
        except Exception as ex:
            LOGGER.warning('Daily report failed: %s', ex)
        time.sleep(60)


def watch(ctl):
    if not getattr(ctl, '_report_thread', None):
        ctl._report_thread = threading.Thread(target=_run, args=(ctl,), daemon=True)
        ctl._report_thread.start()


def test(ctl):
    p = _mine(ctl)
    if parse_time(p.get('report_time')) and send_now(ctl, p):
        LOGGER.warning('Test report sent')
