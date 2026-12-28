"""Which node values send a phone alert."""
TITLE = 'Weather Warnings'
ROW = 'UD Mobile '  # "UD Mobile <alert name>" holds the exact sentence for that alert
# (nodedef, driver, label, bad values or 'count' or 'new', words, good values)
RULES = [('alert', 'GV11', 'weather', 'new', {}, ())]
