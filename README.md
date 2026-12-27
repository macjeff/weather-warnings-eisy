# Weather Warnings for eisy

Know what the warning actually says: National Weather Service warnings, watches and advisories for your actual street address on your eisy, with the alert name and full text, ready for your programs. NEW in 1.1: have your Echo say a sentence you type for each alert; [Alexa Devices](https://github.com/macjeff/alexa-devices-eisy) is supported directly. No account and no key.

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

## Changelog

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
