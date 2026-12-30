# WeatherWarnings

Get National Weather Service warnings, watches and advisories for your area on your eisy, with the actual text. You choose which of 110 alert types you want, each with a simple yes or no. No account or key, and no other computer needed.

**Not your only warning.** Internet, power or the service can fail. Keep a weather radio or phone alerts. U.S. and territories only.

### Setup
1. Install and start the plugin.
2. In Configuration enter your street **address** (for example 100 Main St, Springfield, IL), and your **zip_code** as the backup, and Save. The address is used; the ZIP code is used only if the address is not found.
3. Change any alert type from yes to no, or no to yes.
4. Press **Test Warning** on the controller to check your programs. Your programs will really act on it.

### Optional: announcements (new in 1.1.0)
For the alert types you pick, the plugin can say a sentence you type on an Echo when that alert first shows (and again every 12 hours while it lasts), or switch a button or switch on. In Configuration there is a line named `Announce <alert name>` for the common severe ones. Leave it empty for nothing.
- **A sentence**, for example `There is a Severe Thunderstorm Warning at my house`. Your Echo says it. This needs the **Alexa Devices** plugin, version 2.1 or newer, which is supported directly by Weather Warnings. It is in the eisy plugin store, and its page is https://github.com/macjeff/alexa-devices-eisy . No ISY access is needed for sentences.
- Choose the Echo with the **alexa_device** setting: type its name (for example `Kitchen`) or its number; leave it empty and every Echo speaks (names need Alexa Devices 2.2 or newer; see Pick which Echo speaks below). Speaker groups work too, so one group can reach many Echos. Start one sentence with `[device Kitchen]` (or `[device 14]`) to use a different Echo, with `[announce]` for an announcement chime, and use `{alert}` for the alert's name.
- **A node address** such as `n021_75` turns that button or switch On. This needs **Allow Unrestricted ISY Access** ticked for this plugin (open its configuration in eisy-ui, tick it, Save, and restart the plugin).
- `alexa 3` makes Alexa Devices speak its saved message number 3, if you prefer those. Put the address of its Announcements node in **alexa_node** (it looks like `n057_say`).
- Add your own line for any other alert, named `Announce` and a space and the alert name, for example `Announce Heat Advisory`.
- If an announcement can't be handed on, a notice on the plugin page says what is missing. Everything else works without any of this.
- Test Warning never triggers an announcement.

### Nodes
- **Weather Summary**: Level (Clear, Statement, Advisory, Watch, Warning), number of active alerts, the name of the top alert, and one line each for tornado, thunderstorm, flood, winter, wind, heat, cold and tropical. It sends On for each new warning and Off when no warning is left.
- **Weather Alert 1 to 5**: the most serious alerts, with the alert name, severity, urgency, certainty, minutes left, headline, what to do, two Area boxes and six Details boxes. Text is split between words; anything longer than the boxes hold is in full on the plugin's page.

The plugin page also shows each alert's whole text (turn off with full_text_on_dashboard).

Only the newest alert of each name is shown, so a re-issued statement replaces the earlier one. A Warning replaces the Watch or Advisory for the same hazard. The plugin checks every minute.

### Program ideas
- If Weather Summary is switched On, send a notification.
- If Weather Summary Tornado is Warning, turn all the lights on.

A street address is looked up with the free US Census Bureau service, and stays in your plugin settings. If it is not found, the ZIP code is used. Your ZIP code is sent to zippopotam.us (place data from GeoNames, CC BY 4.0) to find your map position. Data: National Weather Service. Not affiliated with the National Weather Service or NOAA.

## Which area

- **area**: `zip` shows only alerts that cover the spot your address, ZIP code (or latitude and longitude) points to. `county` shows every alert in your county, which includes that spot. `both` means your spot and the whole county, the same list as `county`.

## Extra alerts and the daily report (new in 1.4.0)

Each can be turned off by name with **alert_skip**, a comma list such as `weather data, warnings ended`. Optional **weather_group** sends these extra alerts to another UD Mobile group than alert_group. The alerts for each weather warning itself work as before.

- **Weather data stopped** (on): one message when the National Weather Service cannot be reached for **data_hours** (default 3) hours, because new warnings could be missed, and one more when it is back. alert_skip name: `weather data`.
- **Warnings have ended** (on): one message when the last Warning for your home is over. alert_skip name: `warnings ended`.
- New values: **Alerts Last 24 Hours** and **Minutes Until All Clear** on Weather Summary, and **Minutes Since Update** on the controller.
- **report_time**: add a time such as 8:00 AM to get one message a day naming the alerts of the last 24 hours. Optional **report_group** sends it to another UD Mobile group. Press Send Test Alert to send it now.

## Phone alerts (UD Mobile)

Supports direct UD Mobile alerts: you get one for each new National Weather Service warning, watch, advisory or statement this plugin shows, with no program to write. Off until you turn them on.

1. On your phone, install the UD Mobile app, sign in to this eisy and allow notifications.
2. In this plugin's Configuration, add a custom parameter named `phone_alerts` with the value `yes`, and Save.
3. Optional: to alert one UD Mobile group only, add `alert_group` with the group's name exactly as UD Mobile shows it.
4. Optional: add `alert_message` for your own wording, with {what} where the warning name goes, for example `There is a {what} at home`.
5. Reload the eisy page, open the WeatherWarnings controller node and press **Send Test Alert**.

**Your own sentence for each alert.** A line named `UD Mobile <alert name>`, for example `UD Mobile Tornado Warning`, holds the exact sentence your phone gets for that alert, instead of `alert_message`. Leave it empty for the usual wording. The common severe ones are there; for any other alert type, add a line with `UD Mobile`, a space and the alert name.

## Alexa alerts

Supports Alexa alerts (requires the Alexa Devices plugin): your Echo says each new warning. Off until you turn them on.

1. Install **Alexa Devices**, version 2.2 or newer (2.1 works with Echo numbers only), from the eisy plugin store, and sign it in to Amazon. Page: https://github.com/macjeff/alexa-devices-eisy Forum: https://forum.universal-devices.com/topic/47873-alexa-devices-21-speaks-for-other-plugins/
2. In this plugin's Configuration, add `alexa_alerts` with the value `yes`, and Save.
3. Choose the Echo (optional): see **Pick which Echo speaks** below. Leave `alexa_device` empty and every Echo speaks.
4. Optional: `alexa_message` for your own wording, with {what} where the alert goes. Start it with `[announce]` for a chime.
5. Press **Send Test Alert**. The Echo says it within a few seconds.

`alexa_alerts` speaks every alert type you have set to yes. If you also typed an `Announce` sentence for a type, you will hear both, so use one or the other for that type.

The Test Warning button does not send a phone or Alexa alert. Warnings are checked once a minute, starting a few minutes after the plugin starts. These are extra notice only: keep a weather radio or your phone's emergency alerts.

- **alexa_device**: which Echo or speaker group speaks. Leave it empty and every Echo speaks. To use one, type its **name** (for example `Kitchen`) or its **number** (for example `5`). Capitals, spaces and apostrophes do not matter: `Jeffs office` finds Jeff's office. Names need Alexa Devices 2.2 or newer. See "Pick which Echo speaks" below for how to find the name and the number.

### Pick which Echo speaks

By default every Echo speaks. To use just one:

1. In eisy-ui, open the **Alexa Devices** plugin and click its **Announcements** node.
2. Press **Set Target**. The list shows every Echo and speaker group with its number, like **Kitchen (5)** or **Jeffs office (11)**. Do not choose one; just read it and close the list.
3. Open this plugin's **Configuration** page, add the setting **alexa_device**, and type the name (`Kitchen`) or the number (`5`). Press **Save**.
4. Press **Send Test Alert** on this plugin's controller node and listen. The Echo you picked should speak.

Good to know:
- A name or a number both work. Names are easier to read; numbers are shorter.
- If two Echos have similar names, type the whole name. A name that fits two Echos is refused, and the log says so.
- If the name matches no Echo, nothing is spoken and the log says "no Echo called ...". Check the spelling against the Set Target list.
- Speaker groups work too, so one group can reach many Echos.
- If you ever delete and reinstall Alexa Devices, names keep working, but numbers might change. Check the Set Target list again.
- To pick the Echo for one message only, start `alexa_message` with `[device Kitchen]` or `[device 5]`. Start it with `[announce]` for the announcement chime. You can use both: `[device Kitchen] [announce] Heads up. {what}`.

## Plugin notices

The messages this plugin shows on its own page about a problem (a failed sign-in, a lost connection and the like) can also alert you. Each is a separate setting, off until you add it: add a custom parameter named `Alert on plugin problem to UD Mobile` with the value `yes`, and/or one named `Alert on plugin problem to Alexa` with the value `yes`, then Save. Optional: `notice_group` sends the UD Mobile ones to another group than `alert_group`. Each problem is sent once, when it first appears. Alexa speaks on the Echo or speaker group set in `alexa_device` (empty or 0 is All Devices) and needs the Alexa Devices plugin.

## Changelog

1.4.1 - December 30, 2026
- The Echo for Alexa alerts can be chosen by its name (for example Kitchen) or its number. The Alexa instructions are rewritten step by step. Names need Alexa Devices 2.2 or newer.

1.4.0 - December 28, 2026
- New: a message when the National Weather Service cannot be reached for a few hours, and one when it is back (`weather data`).
- New: a message when the last Warning has ended (`warnings ended`).
- New values: Alerts Last 24 Hours, Minutes Until All Clear and Minutes Since Update.
- New: an optional daily summary of the last 24 hours (`report_time`).
- Your warning alerts are unchanged.

1.3.3 - December 28, 2026
- The license file now lists the open-source projects this plugin was built from.

1.3.2 - December 28, 2026
- Small internal change: an optional local file can adjust when a button is pressed again. No change for you unless you use one.

1.3.1 - December 27, 2026
- Upgraders also get the blank `UD Mobile` sentence lines; help text updated.

1.3.0 - December 27, 2026
- Your own UD Mobile sentence for each alert type: a line named `UD Mobile <alert name>`.

1.2.0 - December 27, 2026
- Direct UD Mobile alerts for each new warning.
- Alexa spoken alerts (needs Alexa Devices 2.1 or newer).
- Send Test Alert button. Both are off until you turn them on.

1.1.0 - December 27, 2026
- New optional announcements: type a sentence for an alert and your Echo says it (needs Alexa Devices 2.1 or newer), or switch a button or switch On (needs Allow Unrestricted ISY Access).

1.0.1 - December 27, 2026
- New address setting: use your actual street address instead of only a ZIP code.

1.0.0 - December 26, 2026
- First store release.

FULLY COMPATIBLE WITH NEW EISY PLUGINS.
