RAIDSCOPE | Windows quick start

Run RaidScope.exe once and keep its console open. The map opens in your default browser at http://127.0.0.1:47831. Close the console to stop. Keep the files together. Start.cmd is an alternative for Python 3.10+ users who prefer running the included source.

1. Auto follows the last scene loaded in your local Tarkov application log, even if the raid has ended. A new scene resets the trail. Auto starts each time you open RaidScope. Browse another map temporarily and the next raid will switch automatically. Click Auto to stay on one map until you click Manual or reopen the app. If the log or map is unavailable, use the map picker.
2. Use Tarkov's own screenshot key (normally Print Screen). Each new screenshot updates the cyan arrow and trail. Load latest uses the newest readable existing screenshot. The app reads coordinate and rotation fields from filenames in Documents\Escape from Tarkov\Screenshots. For a custom location drag the screenshot folder onto RaidScope.exe. Disable other tools that move or delete screenshots if updates are missed.
3. Scroll to zoom, drag to pan. Fit restores the full map. Follow recenters on each fix. Right-click for a waypoint. Ruler measures between two clicks. Clear removes both. Alt + Up / Down cycles floors.
4. Pick layers independently. E indicates shared extracts. Search all layers for a specific key, quest zone or extract and select a result to mark it. Markers span floors. Y is world elevation. Not all doors, quest steps, spawns or extraction conditions are documented. Check availability in raid.
5. Click ! markers to see objectives and rewards. Choose overlapping locations from the dropdown. Click a location in a quest to zoom to it. Checkmarks are manual, stored in the browser, and independent of game progress. Red skulls indicate potential boss areas. Some roaming bosses only appear in the roster. Blue K icons mark locks and show the relevant key. The PvE snapshot includes separate Factory night and Ground Zero 21+ variants.
6. Market and Ammo search the cached PvE catalog. Click headings to sort. Stars and layer settings persist in this browser. Refresh updates RUB prices from Tarkov.dev, up to once per five minutes. Times vary by item. Click an item to open its external page.

7. PvE quest journal reads the retained application and push notification logs on startup, then checks recent sessions every few seconds. Active, Completed and Failed reflect the most recent matching event in a confirmed PvE session. Unknown means no matching event. This is not a profile sync. Missing logs, old characters, resets, unlisted tasks or missing notifications can affect results. Individual objectives and counters remain manual. Each launch starts with Active quests only. Checking an objective hides every pin tied to that objective. Uncheck it in the journal to restore those pins. Checkmarks persist in this browser. Green markers are active. The journal dropdown covers all maps.
8. Quest cards request gallery metadata from the Escape from Tarkov Wiki on Fandom and load the photos directly from its image host. This sends the requested wiki page and image names, never your log files. Internet is required for photos. Click to enlarge, then press Escape. Captions and section headings help rank the images. Check the remaining photos or guide if the first image does not match. Gallery metadata is cached in memory for up to an hour. Wiki photos belong to their respective contributors and rights holders.
https://escapefromtarkov.fandom.com/wiki/Invasive_Therapy

9. Night mode uses compact controls. Quest pins display M for Main, B for Basement or a floor number where known. The footer shows your estimated level at the last screenshot. Follow player floor changes the drawing when available. Selecting a floor manually pauses floor follow. Enable it again in the Raid section. Floors use the community map height ranges and building bounds, so stairs and outdoor terrain can be ambiguous. Some upper floors in Customs and Reserve have labels only. Terminal and Woods show elevation instead of a player floor.
 
The angle is clockwise from screen up. It represents the camera at the last capture. The app reads local map-load events and does not read game memory, automate gameplay, delete files from your screenshot folder or upload screenshots. Tracking runs locally. No Pilot account required.

Community data snapshot bundled December 28, 2026. Static map, quest and item data may change with patches.
Data https://tarkov.dev/api and https://json.tarkov.dev/pve/
Map calibration https://github.com/the-hideout/tarkov-dev/blob/main/src/data/maps.json
Original SVG maps by Shebuka and contributors, supplied unchanged via assets.tarkov.dev. Floor visibility and scaling applied at display time. Maps and adapted map views licensed CC BY-NC-SA 4.0.
https://github.com/the-hideout/tarkov-dev-svg-maps
https://creativecommons.org/licenses/by-nc-sa/4.0/
Personal noncommercial companion. Unaffiliated with Battlestate Games, Tarkov Market or Tarkov Pilot. Escape from Tarkov and game content belong to their respective owners.




10. Lighthouse. Use Zoom to a building and the header floor selector. The Grand Chalet, USEC cottage and water treatment plant have selected floor overlays. Alternate plans are only shown for buildings with a matching inset. For the island, tower, village and annex use the reference sheets. The Jindouz community map loads online from the Escape from Tarkov Wiki. Attribution and source https://escapefromtarkov.fandom.com/wiki/File:Jindouz_Lighthouse_Map_V1.png
Floor alignment and height bands are estimates using PvE points. No precise indoor positioning is guaranteed.
11. After a screenshot, quest arrows compare against your player, even if you manually view another floor. Up means higher, down means lower, and = means same floor or similar elevation. The card distinguishes floor estimates from vertical distance. Across separate buildings, mountains and unmapped floors, elevation can reflect terrain. The card updates as screenshots arrive.
12. End of the Line. Six floor plans from https://www.eftarkov.com/map/6abfb97d7cf98258c40ebf11 load from EFTarkov when the local files are missing. Map up follows positive Z. Use the floor selector or Alt + Up / Down to fit a floor. Re-enable Follow player floor after manual selection. Other floors toggles dimmed markers and off-floor edge pointers. The plans use estimated alignment and elevation thresholds. Stairs, tunnels and room positions may be several meters off. If local plans are unavailable the app requests them from EFTarkov and falls back to a grid if offline.

13. Screenshot zoom. Follow screenshots centers each in-bounds capture on your position. Street is the default (about 83 pixels per 10 m). Choose Wide, Close, Keep current or zoom manually and choose Save current. Custom zoom is remembered in this browser. Fit returns to the overview until the next capture. Disable Follow screenshots to avoid moving the map.
14. Update (top right) refreshes the supported PvE maps, SVGs, map markers, extracts, bosses, quests, trader names, item and ammo catalog and market prices from Tarkov.dev. The data refresh clears in-memory gallery lookups. Online reference images load when viewed. Update also checks for a newer stable Windows release on GitHub. Public data downloads require internet and a writable application folder. RaidScope checks the downloaded data before switching between data-a and data-b using active.txt. If the update fails, the last successful dataset stays active. Your screenshot and quest log files are never uploaded.

15. Map icons. Open Icon key in the Layers panel to review the symbols. Checked layers are visible. Enable Loot containers to filter by category. A numbered badge counts nearby markers, which can include different types. Click to choose a marker or zoom into the group. Short leader lines connect offset icons to the underlying position. Hover for the name, elevation and straight-line distance from the last fix. Press / to search, Escape to close a panel. The navigation arrow recenters on your last fix. Reset restores the default layer selection.

16. Locked rooms. Click a key icon and select the door if markers overlap. The app looks up the key image, latest PvE low price, 24-hour average, scan time and quest uses. The first key lookup requests a price refresh, limited to once every five minutes. Prices are snapshots. Room contents are possible spawns listed under Behind the Lock on the Escape from Tarkov Wiki. Actual loot varies. If a room list is unavailable, any nearby containers are labeled separately. Online lookups send the public item or page identifier to Tarkov.dev or Fandom. These lookups do not include logs, screenshots or player positions.
17. Edge exits. After taking a screenshot, zoom in or use Street zoom. Enabled PMC, shared and Scav exit layers produce clickable arrows with straight-line distances to off-screen exits. A + count indicates additional exits. Open an arrow to choose a destination or set a waypoint. Clock directions use the camera heading at your last capture. These are possible exits. Check the in-game extraction list and terrain. Use Edge exits in the Raid section to hide the arrows.

18. Edge quests. Enabled by default under Raid, next to Edge exits. With the Quests layer enabled, zoom in after a screenshot to see green ! labels for active, unchecked objectives outside the visible map. Each pointer gives the direction and straight-line distance from the last fix. The height symbol compares floors where available, or elevation elsewhere. Click to see the objective and hover to see its full details. Both edge toggles are saved independently in this browser.

19. Open PvE journal and select The Guiding Hand to browse all ten entries in chain order. Active quests only still controls the map. Select All quest markers to preview other steps. Area markers indicate approximate search locations. Distances are estimates and elevation arrows are suppressed for these areas. Map-wide combat, turn-ins and objectives without reliable locations stay in the checklist. The two Woods transit pins for Invitation share one checkbox. Check the gallery for exact visual clues.

20. Missing from Tarkov.dev shows unmatched PvE quest events. The app sends each unknown quest template ID to the public task directory at www.eftarkov.com to look up the English title. It requests that title from the Escape from Tarkov Wiki on Fandom. Sites can see requests and your IP. No screenshot, raw log, account ID, quest status or timestamp is uploaded. Automatic lookups run in the background, prioritizing active quests, and cache results locally in wiki-cache.json. Keep this file private. Results refresh after a day, failed requests after six hours. Enter a wiki page title on a fallback card to save a manual match. A match needs a readable Objectives section. Temporary or unpublished tasks may stay unmatched. Wiki text alone cannot provide map coordinates.

21. Right-click the waypoint again to remove it without clearing ruler measurements. Right-click elsewhere to move it.

Quest references and location estimates
https://escapefromtarkov.fandom.com/wiki/The_Guiding_Hand_-_Failed_Retreat
https://escapefromtarkov.fandom.com/wiki/The_Guiding_Hand_-_Invitation
https://www.eftarkov.com/task/6afff81825e7cd0e1237ec46
https://www.eftarkov.com/task/6afff81825e7cd0e1237ebb0
Individual cards link to their sources. Wiki content is credited to Escape from Tarkov Wiki contributors under CC BY-NC-SA unless otherwise noted. Directory and wiki data can differ between patches.


22. Windows app upgrades (1.3.0 and later). Click Update to refresh game data and check the official RaidScope GitHub releases. A newer stable version downloads and installs automatically. The app checks the ZIP size and SHA-256 against GitHub metadata, replaces only the application files and restarts on the same local address. Keep the console and tab open. A failed startup triggers rollback. Previous application files remain under .raid-update-*/previous. Data and app updates are independent. No automatic upgrades run in the background.

Keep the same browser, profile and local address for saved objectives, layers, zoom preferences and favorites. Clearing browser storage or using a private tab can lose these. Quest status is reconstructed from retained PvE logs. The updater leaves those logs, screenshot files, active.txt, data folders and wiki-cache.json alone during application replacement. A normal data refresh still rotates the data folders. Source users receive version notices and should update their source checkout manually. Keep the executable named RaidScope.exe and use a writable folder.


23. Folders (v1.4.0). If your game folders are missing, choose a common location, click Browse or paste the full local path. Click Save folders. Auto returns a field to automatic detection. Paths are stored locally in %LOCALAPPDATA%\RaidScope\folders.json and apply to the Windows user. A folder marked Found exists but may not contain game files. Check for Tarkov screenshot filenames and log_ session folders.

Screenshots usually live under Documents\Escape from Tarkov\Screenshots or OneDrive\Documents\Escape from Tarkov\Screenshots.
Logs usually live under C:\Battlestate Games\EFT\Logs or D:\SteamLibrary\steamapps\common\Escape from Tarkov\build\Logs.
Map images are optional. The release executable includes standard maps and data. Alternate SVGs must use the same coordinates and layer IDs. Local reference images use lighthouse-reference.png and eol-reference.png. End of the Line accepts eol-depot.svg, eol-control.svg, eol-terragroup.svg, eol-residential.svg, eol-medical.svg and eol-upper.svg. If these files are absent the app requests the floor from EFTarkov. If offline, use the grid. External wiki and market images load online. Never share your local settings, wiki cache, logs or screenshots.

24. End of the Line. Find pickups and exits jumps to individual floors. Pickup preview shows candidate NODE-3 and tunnel map locations. Mark spot searched hides an individual spawn until New raid. Check the objective only once the required number has been collected. Floor heights and locations are estimates.

25. Squad sharing

Use the Squad button in a current Edge or Chrome tab. Each player runs their own copy of RaidScope. Set a callsign and choose whether to share your last screenshot position, your waypoints, or both.

1. Host selects Create invite and privately sends the code to one teammate.
2. Teammate selects Join squad, pastes the invite, and selects Create reply. Send the reply back privately.
3. Host pastes the reply and selects Connect. Use Invite another for each additional player, up to six total. Codes expire after five minutes.

Take a fresh in-game screenshot to update your position. On the same map, colored arrows show teammates, facing, age of the last fix, distance and relative elevation when available. Positions fade after 90 seconds. Diamonds mark deliberate right-click or Set waypoint pins. Right-click your pin again to remove it. Opening a quest or inspecting a point does not broadcast its location. Use Locate or Pin in the roster to center the view. Other maps appear in the roster only.

Use trusted private messages. Direct WebRTC connections and codes can reveal network addresses. Internet mode uses Google STUN for address discovery. Disable it for LAN-only play. The host forwards squad data, including callsign, map, enabled position with heading and capture time, and enabled waypoint with floor. No screenshot files, local paths, logs or quest progress are shared. Squad members can see enabled markers until you stop sharing or disconnect. Closing the panel keeps sharing active. Leave the squad to disconnect. Reloading, updating, or closing the host tab ends the session. There is no relay service. If a network blocks direct connections, try a shared LAN or private VPN and exchange fresh codes.

26. Steam and Battlestate Launcher detection. The Windows build checks registered install paths, Steam library folders, the EFT manifest and common fixed-drive locations. Auto prefers the most recently active installation and coordinate screenshot folder. If switching installations, allow 20 seconds for detection or open Folders, choose Auto and save. Use Folders to select a custom game root, Steam library or Logs directory. Your own in-game screenshot filenames supply position and heading. Log files enable automatic map selection and quest status. No other player's files or reference screenshots are required. Standard maps and data are bundled. Online photos and End of the Line artwork may require internet.
