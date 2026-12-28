# Weather Warnings for eisy

Know what the warning actually says: National Weather Service warnings, watches and advisories for your actual street address on your eisy, with the alert name and full text, ready for your programs. NEW: Now supports UD Mobile and Alexa direct alerts (requires the [Alexa Devices plugin](https://github.com/macjeff/alexa-devices-eisy)). No account and no key.

**New in 1.3:** type your own UD Mobile sentence for each alert type: add a line named `UD Mobile <alert name>` on the Configuration page, for example `UD Mobile Tornado Warning`.

![A test alert on the node screen](weather-warnings.png)

- Enter your street address so alerts are for your house, or just a ZIP code
- Up to 5 alerts at once, the most serious first, each with the alert name, severity, urgency, minutes left, headline, what to do, area and details
- A summary screen with the level (Clear, Statement, Advisory, Watch, Warning), the top alert, and one line each for tornado, thunderstorm, flood, winter, wind, heat, cold and tropical
- Choose from 110 alert types with a simple yes or no. The common severe ones start as yes
- On is sent for each new warning and Off when no warning is left, so a program can flash lights, make an announcement or send you a notification
- Optional announcements: for the alert types you choose, type a sentence and your Echo says it (needs the Alexa Devices plugin, version 2.1 or newer), or switch a button or switch on (needs Allow Unrestricted ISY Access ticked for this plugin). Test Warning never announces
- Only the newest alert of each name is shown, and a Warning replaces the Watch for the same hazard
- A Test Warning button lets you try your programs

Good to know: U.S. and territories only. It checks every minute, and internet, power or the service can fail, so it is not a replacement for a weather radio or official warnings. Very long text is cut on the node screens and shown in full on the plugin's page. A street address is looked up with the free US Census Bureau service, and a ZIP code with the free zippopotam.us service (place data from GeoNames, CC BY 4.0), to find your map position. Not affiliated with the National Weather Service or NOAA.

## Setup
1. Install and start the plugin.
2. In Configuration enter your street **address** (for example 100 Main St, Springfield, IL) and your **zip_code** as the backup, and Save.
3. Change any alert type from yes to no, or no to yes.
4. Press **Test Warning** on the controller to check your programs. Your programs will really act on it.

## Nodes
- **Weather Summary**: Level (Clear, Statement, Advisory, Watch, Warning), number of active alerts, the name of the top alert, and one line each for tornado, thunderstorm, flood, winter, wind, heat, cold and tropical. It sends On for each new warning and Off when no warning is left.
- **Weather Alert 1 to 5**: the most serious alerts, with the alert name, severity, urgency, certainty, minutes left, headline, what to do, two Area boxes and six Details boxes. Text is split between words; anything longer than the boxes hold is in full on the plugin's page.

The plugin page also shows each alert's whole text (turn off with full_text_on_dashboard).

Only the newest alert of each name is shown, so a re-issued statement replaces the earlier one. A Warning replaces the Watch or Advisory for the same hazard. The plugin checks every minute.

## Program ideas
- If Weather Summary is switched On, send a notification.
- If Weather Summary Tornado is Warning, turn all the lights on.

## Which area

- **area**: `zip` shows only alerts that cover the spot your address, ZIP code (or latitude and longitude) points to. `county` shows every alert in your county, which includes that spot. `both` means your spot and the whole county, the same list as `county`.

## Phone alerts (UD Mobile)

Supports direct UD Mobile alerts: you get one for each new National Weather Service warning, watch, advisory or statement this plugin shows, with no program to write. Off until you turn them on.

1. On your phone, install the UD Mobile app, sign in to this eisy and allow notifications.
2. In this plugin's Configuration, add a custom parameter named `phone_alerts` with the value `yes`, and Save.
3. Optional: to alert one UD Mobile group only, add `alert_group` with the group's name exactly as UD Mobile shows it.
4. Optional: add `alert_message` for your own wording, with {what} where the warning name goes, for example `There is a {what} at home`.
5. Reload the eisy page, open the WeatherWarnings controller node and press **Send Test Alert**.

## Alexa alerts

Supports Alexa alerts (requires the Alexa Devices plugin): your Echo says each new warning. Off until you turn them on.

1. Install **Alexa Devices**, version 2.1 or newer, from the eisy plugin store, and sign it in to Amazon. Page: https://github.com/macjeff/alexa-devices-eisy Forum: https://forum.universal-devices.com/topic/47873-alexa-devices-21-speaks-for-other-plugins/
2. In this plugin's Configuration, add `alexa_alerts` with the value `yes`, and Save.
3. Choose the Echo: `alexa_device` is its number in the Alexa Devices Target list (empty or 0 = All Devices).
4. Optional: `alexa_message` for your own wording, with {what} where the alert goes. Start it with `[announce]` for a chime.
5. Press **Send Test Alert**. The Echo says it within a few seconds.

`alexa_alerts` speaks every alert type you have set to yes. If you also typed an `Announce` sentence for a type, you will hear both, so use one or the other for that type.

The Test Warning button does not send a phone or Alexa alert. Warnings are checked once a minute, starting a few minutes after the plugin starts. These are extra notice only: keep a weather radio or your phone's emergency alerts.

## Changelog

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
- Alexa spoken alerts (requires the [Alexa Devices plugin](https://github.com/macjeff/alexa-devices-eisy), 2.1 or newer).
- Send Test Alert button. Both are off until you turn them on.

1.1.0 - December 27, 2026
- New optional announcements: type a sentence for an alert and your Echo says it (needs Alexa Devices 2.1 or newer), or switch a button or switch on (needs Allow Unrestricted ISY Access).
- Includes 1.0.1 and 1.0.2: new address setting, use your actual street address instead of only a ZIP code, with a reminder on the plugin page until you fill it in.

1.0.2 - December 27, 2026
- A message on the plugin page asks you to type in your street address and goes away when you do. The address box is now added for people who update.

1.0.1 - December 27, 2026
- New address setting: use your actual street address instead of only a ZIP code.

1.0.0 - December 26, 2026
- First store release.

FULLY COMPATIBLE WITH NEW EISY PLUGINS.
