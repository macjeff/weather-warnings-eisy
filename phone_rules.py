"""Which node values send a phone alert."""
TITLE = 'Weather Warnings'
# (nodedef, driver, label, bad values or 'count' or 'new', words, good values)
RULES = [('alert', 'GV11', 'weather', 'new', {}, ())]
