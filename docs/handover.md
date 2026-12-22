# The Napoleonic Wars: handover

Status on 2026-12-21:
- **Version:** v0.2.4 (`module.json`): the table plus the three scenarios' set-ups and the shared standards. Latest .vmod: `dist/` after `./build.sh`;
  delivered copy: iCloud "Claude Vassal Development/The Napoleonic Wars/TheNapoleonicWars.vmod" with its stub.
- **Source art:** private art-gmt `napoleonic-wars/art` (community module TNW2E 1.1.1 pictures unchanged, the rules
  PDFs, `cards-text.json`), fetched by `./build.sh`; the community module itself in `napoleonic-wars/sources`.
- **Plan:** docs/plan.md (milestones v0.1 to v1.0). Started 2026-12-21 from the core template (core 296c247).

## Decisions and rulings
- 2026-12-21: rules source is the 2008 living rules v1.3f and Playbook (Mark gave the links). An AI-written "rules and
  errata" PDF is not used for rulings.
- Map data (src/data/map.json) was read from the map picture and checked by eye: 165 duchies, 15 sea zones (rule 3,
  Zone), 292 connections (normal 177, rough 75, pass 33, strait 4, marsh 3), 61 ports. Key duchies per nation agree
  with the Key Control Track (the build checks it). The community module's Apulia zone sat on Abruzzi: moved.
  Readings to confirm: Constantinople is a port on both the Black Sea and the Aegean; Copenhagen on the Skaggerak and
  the Baltic; Gibraltar on the S. Atlantic and W. Mediterranean.
- Force limits and 1805 set-up from the Headquarters Displays (src/data/nations.json); leaders' ratings from the
  counters (src/data/leaders.json). Russia's HQ Display prints a leader limit of 8 but there are 7 Russian leader
  counters: the module has the 7, as the designer-side FAQ says ("There are only seven leaders, not eight",
  boardgamers.org/specific/nappy.htm).
- Counters: the rules show 6- and 8-Unit pieces (2.2) for stacking. They were real (the FAQ mentions their "late
  addition"; the 2010 first-edition Vassal module has FR 6, FR 8, AU 6, PR 6, BR 6, RU 6) but the community module
  we take art from has none, so neither does this one (make change with 1, 2 and 4).
- 1812 Keys: the Playbook prints France 24, Austria 6, Prussia 2, but the listed set-up gives France 18, Austria 9,
  Prussia 5 by the map (the 1813 and 1805 figures all match a count). The track ends at 20 in both editions; the
  Key marker's +1 side is only for The Emperor Commands (card 1, 15.5). No ruling found (BGG unreadable to us).
  None of the ~600 BGG threads raises it (read 2026-12-21). Mark chose (2026-12-21) the count from the map: France 18,
  Austria 9, Prussia 5; the Imperial total 34 that 1812 rule 5 uses is the same either way (the build checks it).
- Card data (src/data/cards.json): number, title, CP, CP colour (red/green: a Neutral Proxy must play the event,
  5.31), Response/Battle/Foreign War bar, DISCARD, timed (hourglass, 6.19), "not playable in 1805" (6.18). The card
  text is GMT's and lives only in art-gmt `cards-text.json`.

## Module
- Main map "Europe": the community board picture (map, Control Chart tracks, nine Headquarters Displays). Zones: every
  track box and Diplomatic Track box (named as printed: "French Pact", "Key 13", "Resource 1", "Turn 1 (1805-06)",
  "Movement Track: France", "Regroup Box: Spain"), the Unaligned column by row, the Army Group holding boxes,
  Offboard Fleets, Active/Inactive Events and the HQ Displays (free placement), then one zone over the printed map
  whose places are the duchies and sea zones by name.
- Set-up (Setup.java, src/data/scenarios.json): every counter starts in the Force Pool; a new game opens the Set-up
  window (scenario, players). build.py turns scenarios.json into scenarios/<key>.txt lines (L log, V property,
  P place a piece, D deal, A Active Event) and data/places.txt; Setup.run plays them as one Command (undoable).
  1805: 4.1-4.4 (Prussian Consul and Resources by player count). 1812/1813: Playbook 3 pages 16-17 (1812 Keys: see
  Decisions). Minors' consuls are off the track in
  1812/1813 (Diplomatic Track out of play); only +1 CP markers go in the Camps.
- Force Pool window: every counter not in play by nation and kind (units, leaders, squadrons, Flags, markers).
  Mark, 2026-12-21: tall stacks spilled and Flags merged; now stacks of at most ~5 (up to four a cell, offset 3 px),
  one stack per marker kind, wider Squadrons/Markers columns (layout.POOL_WIDTHS). Bevelled counters (core bevel.py, synced core
  f3371fa): every counter picture in K.pieces(), build copies only. `TEST_PROPS="-Dcheck.poolsnap=out/pool.png"
  ./build.sh` draws the window to a picture.
- Decks: the Draw Pile on the map's Draw Pile box (110 cards, shuffled); each minor's hand (and Prussia's) face down on
  its Proxy Deck box; Cards window: Discard Pile, Removed From Game. Each Power's hand is its own window (side-only;
  combined sides from 4.31 and Playbook 3: module.json sides, COMBINED in build.py and Setup.seats agree; the 1813
  three-player Austria goes with Britain, as Playbook 3 1813 rule 1 says it joins "under the British player's command").
- Pieces: Ctrl+F flips (squadron in Port, leader to Unit, Flag to French side, Consul/Keys +1), Ctrl+D removes; both
  logged. Markers window: game markers. Charts: Battleground, Control Chart, Sequence of Play. Help: guide and the GMT
  rules links (help/rules.html).
- About (GameAbout.java, core-rules "About"): the 2nd edition box cover (art-gmt `TNW_cover_2nd.jpg`, BGG pic1445591,
  666x882, the largest found) with a panel giving the title and version (src/art.py about_window, at the cover's own
  pixels); the cover opens GMT's page, as does Find a copy (GMT now sells the 25th Anniversary Edition, p-1267). The
  Dock icon and Vassal's own About picture are the cover's top square (about.png). Mark, 2026-12-21, of the old drawn
  placeholder: "this bland and crap. What happenned to using the box art ??"
- data/map.txt and data/cards.txt in the .vmod: the map and card data for the rules code (v0.2 on).

## Standards (as Here I Stand)
- Undo/Redo: Steps.java (vbase.undo), recording drags (TnwMover replaces PieceMover on every map), rolls (Dice) and
  the set-up. Not yet recorded: Ctrl+F/Ctrl+D on pieces (comes with the rules engine's actions).
- Anyone up for a game? (core 22c974d, base v0.22.0): Tools menu, Discord post. Welcome's TurnBased host gives the
  scenario title as label() and Setup.sides(scenario, players) as sides(), so the ask ends once those seats are in.
  Asking stays off until the dice service 0.6.39 is deployed. Privacy date 22 December 2026.
- Fair Play dice: Dice.java (toolbar "Roll dice"). Discord status: TnwDiscord.java, asset "napoleonicwars" (Mark to
  upload a picture). Turn-based play: awaiting side is the mover until the turn engine. Hidden hands (vbase.hands,
  HisHands in HIS) not yet: with the card play of v0.2+. Original-language option: nothing to translate (English
  rules only).

## Reports
- Report service id `TheNapoleonicWars`: registered 2026-12-21 (fairplay-service PR 65, needs Mark's deploy;
  vassal-module-issues PR 141).

## Tests
- `Check`: runs Setup.run("1805", 5) then checks 1805 places of leaders, Consuls and markers, squadron counts, a duchy-to-duchy move logged by name, a
  logged flip; the build checks the map data (connections, ports, key counts) and the card count.

## Open items
- Next (docs/plan.md): turn engine, mulligans, guide, hidden hands.
- Discord picture; fairplay-service deploy (Mark).
- By hand: `TEST_PROPS="-Dcheck.scenario=1812 -Dcheck.players=3" ./build.sh` sets up another scenario (all three
  scenarios for every player count passed on 2026-12-21).
