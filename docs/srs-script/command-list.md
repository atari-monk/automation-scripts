# command listing tool

- Python CLI script for listing available script names
- Scripts organized into named groups
- Each group contains a list of script names
- Groups and scripts defined as data in a JSON configuration file
- Load and parse the JSON configuration file at runtime
- No script execution, listing only

## JSON configuration

- Store group definitions and their associated script names in a JSON file
- Each group must have a unique name
- Each group contains a list of script names
- The JSON file must be the single source of truth for available groups and scripts
- Handle missing or invalid JSON configuration files with an appropriate error message

## Default behavior

- No arguments: print all groups and their scripts
- Group names displayed as titles
- Script names displayed as bullet points underneath their groups

## Group filtering

- `--group <name>`: print only the specified group and its scripts
- Unknown group: display an error message

## Group listing

- `--groups`: print all group names without listing their scripts
