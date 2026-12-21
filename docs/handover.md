# The Napoleonic Wars: handover

Status on 2026-12-21:
- **Version:** v0.1.0 (`module.json`): the table (plan milestone v0.1). Latest .vmod: `dist/` after `./build.sh`;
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
  counters: the module has the 7.
- Counters: the rules mention a few 6- and 8-Unit pieces (2.2) for stacking; the community module has none, so
  neither does this one (make change with 1, 2 and 4).
- Card data (src/data/cards.json): number, title, CP, CP colour (red/green: a Neutral Proxy must play the event,
  5.31), Response/Battle/Foreign War bar, DISCARD, timed (hourglass, 6.19), "not playable in 1805" (6.18). The card
  text is GMT's and lives only in art-gmt `cards-text.json`.

## Module
- Main map "Europe": the community board picture (map, Control Chart tracks, nine Headquarters Displays). Zones: every
  track box and Diplomatic Track box (named as printed: "French Pact", "Key 13", "Resource 1", "Turn 1 (1805-06)",
  "Movement Track: France", "Regroup Box: Spain"), the Unaligned column by row, the Army Group holding boxes,
  Offboard Fleets, Active/Inactive Events and the HQ Displays (free placement), then one zone over the printed map
  whose places are the duchies and sea zones by name.
- Set-up (4.1, 4.2): five players (each Power's Resource on 1, the Prussian Consul on its HQ Display). Fewer players:
  help says what to move; v0.2's Setup will ask.
- Force Pool window: every counter not in play by nation and kind (units, leaders, squadrons, Flags, markers).
- Decks: the Draw Pile on the map's Draw Pile box (110 cards, shuffled); each minor's hand (and Prussia's) face down on
  its Proxy Deck box; Cards window: Discard Pile, Removed From Game. Each Power's hand is its own window (side-only;
  combined sides "Coalition (two players)" and "Russia and Austria", 4.31).
- Pieces: Ctrl+F flips (squadron in Port, leader to Unit, Flag to French side, Consul/Keys +1), Ctrl+D removes; both
  logged. Markers window: game markers. Charts: Battleground, Control Chart, Sequence of Play. Help: guide and the GMT
  rules links (help/rules.html).
- data/map.txt and data/cards.txt in the .vmod: the map and card data for the rules code (v0.2 on).

## Reports
- Report service id `TheNapoleonicWars` (module.json): not yet registered with tools/register-reports.py.

## Tests
- `Check`: 1805 places of leaders, Consuls and markers, squadron counts, a duchy-to-duchy move logged by name, a
  logged flip; the build checks the map data (connections, ports, key counts) and the card count.

## Open items
- v0.2 (docs/plan.md): turn engine, Setup by number of players, dealing, undo, guide.
- Register the report id; Discord picture.
