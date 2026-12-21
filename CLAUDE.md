# The Napoleonic Wars Vassal module: notes for Claude

Generated-from-source Vassal module, made from the core template. Read first:
- `docs/core-rules.md`: the rules for every module (building, logs, player text, art, delivery, workflow).
  A core file: to change a rule, change it in the core repo and sync.
- `README.md`: layout, build and tests. `docs/handover.md`: current state and decisions (keep it up to date
  at the end of each piece of work). `docs/copyright.md`: rights.

## Core files and game files
Files listed in `core-files.txt` come from the core repo (`core` in `module.json`); `.core-version` says
which core commit they match. Don't edit them here: change them in core (the core thread), then run
`tools/sync-core.sh` in this repo, rebuild, and open a pull request. Everything else is this game's.
`tools/sync-core.sh --check` says whether this repo is behind core; run it at the start of a thread.

## This game
- Game: The Napoleonic Wars, 2nd edition (GMT Games 2008, designer Mark McLaughlin). Powers France, Britain,
  Austria, Russia, Prussia; Minors Ottoman Turks, Spain, Sweden, Denmark; 2-5 players (4.3).
- Rules source: GMT's living rules v1.3f (2008) and the Playbook, in art-gmt `napoleonic-wars/art/rules` and the
  project's files at napoleonicwars/rules (with .txt extracts). Cite the rule number in every "Rules check" line and
  code comment. The rule book beats Mark's suggestions; tell him when they differ. Designer-side FAQ and errata
  (for living rules v1.2, 2003): http://www.boardgamers.org/specific/nappy.htm (found 2026-12-21; e.g. Russia has
  seven leaders, not eight). Community FAQ index: rulespal.com/napoleonic-wars/faq (unofficial). An AI-written
  "rules and errata" summary (2026-12-21) is not a source.
- Art: community module TNW2E 1.1.1, in art-gmt `napoleonic-wars/art` (fetched by `./build.sh`); assumed covered by
  GMT's standing Vassal approval, as for Here I Stand. Card text goes in art-gmt, never in this repo.
- Public-ready repo, code only: never commit GMT's art, rule books, card text or scans here.
- Enforcement (Fleet standard): refuse an illegal action at the earliest point the player can still fix it; one
  legality test for the bar, keys, drags and menus; undo for the last action, the impulse and the phase; Free mode.
- Bots for every power (Mark, 2026-12-21, "the same job as Here I Stand"). Plan and milestones: docs/plan.md.
