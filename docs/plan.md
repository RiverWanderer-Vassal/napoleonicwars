# The Napoleonic Wars: plan and milestones

Proposed 2026-12-21 (Mark: "the same job on TNW that you did on HIS"): a fully rules-enforced module with bots for
every power, built as Here I Stand was. Each milestone is one or more pull requests, delivered to iCloud
"Claude Vassal Development/The Napoleonic Wars" and tested by Mark in Vassal.

## Sources
- Rules: GMT living rules, 2nd edition, version 1.3f (2008), and the Playbook (player's notes, sample turn,
  scenarios). Both are GMT's public PDFs (gmtgames.com/living_rules), kept in art-gmt `napoleonic-wars/art/rules`
  and project files `napoleonicwars/rules` with text extracts.
- Card text: read from the 110 card pictures (and the 9 headquarters displays' Reserves) into art-gmt
  `napoleonic-wars/art/cards-text.json`, never into this public repo.
- FAQ: none official found yet. RulesPal's community FAQ (rulespal.com/napoleonic-wars/faq) is a lead only.
  The "rules and errata" PDF Mark found on 2026-12-21 is an AI-written summary, not GMT's or the designer's, and
  contradicts the rule book (for example on the Peace roll, 5.8); it is not used for rulings.
- Art: community module TNW2E 1.1.1 (Vassal 3.7.16), in art-gmt `napoleonic-wars/art` (pictures unchanged) and
  `napoleonic-wars/sources` (the .vmod). Assumed covered by GMT's standing Vassal approval, as for Here I Stand.
- No official solitaire system; the bots are designed from the rules and the Playbook's player's notes.

## The game in brief (for planning)
Five Powers (France, Britain, Austria, Russia, Prussia) and four Minors (Ottoman Turks, Spain, Sweden, Denmark);
2-5 players (4.3): with two, Imperial (France, its Pact Allies) against Coalition (Britain, Russia, Austria); with
three, one person plays Russia and Austria; Prussia is a Proxy below five players. Turns 1805-1815 (five, or six if
Napoleon abdicates), impulses in Movement Track order with preemption, cards as events or CPs, Reserves and
Resources, Diplomatic Track (Consuls, Camps, Pacts), point-to-point land war (Armies, Army Groups, interception and
evasion, battle, siege), naval affairs (squadrons, patrol, blockade, convoy), Interphase, conquest and submission,
Peace die roll, victory by Key gains.

## Shape of the module (standards)
- Core and vassal-base standards: generated from source, tests in every build, every action in the chat log,
  Help > Report an issue, test reports on close or crash, game logs, About and Dock icon from the box art, Discord
  status, translations with the English originals in Help.
- From Here I Stand and CCUE: prompts on or by the piece, "Your choice" window, click a space for its options,
  legal destinations lit, hidden hands, undo for the last action, the impulse and the phase, a Free mode switch.
- Enforcement (Fleet standard): refuse an illegal action at the earliest point it can still be fixed; one legality
  test shared by the bar, keys, drags and menus.
- One rules engine in Java (`Engine.act`), with game data (duchies, sea zones, connections, ports, fortresses,
  keys, leaders, counter limits, cards, set-up) in source files checked by tests against the rules.

## Milestones
| Version | What it brings | Playable as |
|---|---|---|
| v0.1 | The table: map with every Duchy, sea Zone, connection (solid, dashed, marsh, strait), Port, Fortress, Key and Capital as data; every piece within the printed limits; the nine Headquarters Displays with Reserves; Control Chart (Turn and Key tracks, Diplomatic Track, Camps); Battleground chart; deck and hidden hands; the 1805 set-up for 2 to 5 players; Help with the rule book and Playbook | Hand-moved, fully logged |
| v0.2 | Turn engine: deal by Keys, mulligans, impulses and preemption, passes, Reserves and Resources, timed events, end of Turn (Attrition, naval builds, conquests, Peace roll), Interphase; undo; the guide | Turns guided, actions by hand |
| v0.3 | Land war: builds, Flags, movement (Armies, Army Groups, forced march, attrition), interception and evasion, battle, rout, overrun, sieges | Land war enforced |
| v0.4 | Naval affairs: squadrons, refit, patrol, interception, naval battle, blockade, convoy, offboard fleets | Naval war enforced |
| v0.5 | Diplomacy and politics: Diplomatic Track, Pacts, Camps, declarations of war, Proxy builds and red/green cards, conquest and submission, Foreign Wars, victory | Every rule enforced |
| v0.6 | Every card event and Reserve, Response and Battle cards | Whole game enforced, 2 to 5 players |
| v0.7 | Bots for the two-player game: Imperial and Coalition | Two-player solo or bot against bot |
| v0.8 | Bots for every Power in 3 to 5 player games, with Pact Proxies and bot diplomacy (Camp changes) | Any mix of people and bots |
| v1.0 | Many bot-against-bot games with no refused step; tutorial; tidy-up | Release candidate |

Each bot plays through the same entry points as a player, scores candidate actions with a power-specific policy
from the rules and the Playbook's player's notes, with some randomness, and logs its reasoning in short lines.
