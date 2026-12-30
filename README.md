# RaidScope

A lightweight Windows companion for Escape from Tarkov PvE. Follow your position from screenshot filenames, see active quest objectives, and browse extracts, bosses, key rooms and flea prices in a local browser tab.

## Run on Windows

1. Download **RaidScope-Windows.zip** from [Releases](../../releases/latest).
2. Extract the entire folder. Keep the files together and run **RaidScope.exe**.
3. Keep the console open while playing. Take an in-game screenshot to recenter the map. Close the console to stop.

To run from source with Python 3.10 or newer, run `python -B server.py` from the repository directory. No extra runtime packages are required. For a Windows executable, install PyInstaller and run `python -m PyInstaller --onefile --name RaidScope server.py`. Place the resulting executable alongside index.html and the data files.

## Folder setup

Use **Folders** in the header. If RaidScope cannot find the game folders, setup opens automatically. Select a common location marked **Found**, use **Browse**, or paste a full local path. Select **Save folders** to apply. **Auto** clears an override. You can close setup and use maps without tracking.

| Selection | Common locations |
| --- | --- |
| Screenshots | Documents or OneDrive → Documents → Escape from Tarkov → Screenshots |
| Steam logs | SteamLibrary → steamapps → common → Escape from Tarkov → build → Logs |
| Launcher logs | Battlestate Games → EFT → Logs |
| Optional map images | An extracted RaidScope folder or Documents → RaidScope → Maps |

Use the game’s screenshot key. Windows capture tools generally omit the coordinates. The log picker accepts a Logs directory, a session subfolder or a game folder containing Logs. Folder paths are stored only in %LOCALAPPDATA%\RaidScope\folders.json on this PC.

The release executable contains fallback copies of the standard maps, page and data. End of the Line loads six plans from [EFTarkov](https://www.eftarkov.com/map/6abfb97d7cf98258c40ebf11) when local copies are unavailable. The setup panel lists accepted image names. Optional reference sheets and wiki galleries require internet unless local reference sheets are selected. Match the original scale and alignment. A different layout may misplace markers.

## Updating

Starting with **v1.3.0**, click **Update** to refresh PvE data and install newer stable Windows releases from this repository. Keep the tab and console open during restart. The updater verifies the GitHub asset size and SHA-256 and rolls back if the new server fails to start. Source installations receive a version notice.

For older versions, close RaidScope and extract the latest Windows ZIP over your existing app folder once. Keep your browser profile, saved site data, game logs and wiki-cache.json. Never share your installed folder as a release.

## Quest journal

Open **PvE journal → The Guiding Hand** for the ten linked tasks. The map defaults to active tasks. A checkmark hides all pins for that objective. Approximate areas have no elevation arrows. Map-wide tasks and objectives with no confirmed location remain in the journal. Right-click to place a waypoint and right-click it again to remove it.

## Privacy and data

RaidScope reads local game logs and screenshot filenames. It binds to localhost. For missing quests, it queries EFTarkov.com with the quest template ID and requests the title from the Escape from Tarkov Wiki. Requests reveal your IP to those services. Quest status, player position, logs and screenshots stay local. Keep wiki-cache.json private. Progress depends on retained PvE notifications. Objective checkboxes are manual.

See [the full guide](README.txt) for controls, limitations, public data sources and attribution. Maps by Shebuka and contributors under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). Data from Tarkov.dev, EFTarkov.com and Escape from Tarkov Wiki contributors. Independent, noncommercial project unaffiliated with Battlestate Games.
