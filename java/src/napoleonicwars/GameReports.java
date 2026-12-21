// SPDX-License-Identifier: LicenseRef-Fan-Module-1.0 (see LICENSE): The Napoleonic Wars game code, not LGPL.
package napoleonicwars;

/**
 * The Napoleonic Wars's side of the logs and reports (game file: edit freely). The shared code is vmcore (core files):
 * GameLogs logs every game to Documents/Vassal Module Logs/The Napoleonic Wars; Reports gives Help > Report an issue or request
 * and, when a game that saw play is closed or crashes, the test-report prompt (summary, optional email; sent as one issue
 * per game on the public vassal-module-issues, no GitHub account needed). docs/core-rules.md, "Reporting".
 * <p>
 * The service must list module() (tools/register-reports.py, then Mark deploys). Override whereNow() to say where the
 * game stands ("Turn 3, Movement phase"), categories() for Help > Report's list, and t()/en() for the texts in the
 * player's language (keys report.* and test.*; English built in).
 */
final class GameReports extends vmcore.Reports.Host {
  @Override public String module() { return "TheNapoleonicWars"; }
  @Override public String name() { return "The Napoleonic Wars"; }
  @Override public String prefix() { return "napoleonicwars"; }

  /** Installs the logs, then the reports (they need the logs); call once from the module's addTo. */
  static void install() {
    vmcore.GameLogs.install(new vmcore.GameLogs.Setup("The Napoleonic Wars", "TNW", "The Napoleonic Wars", () -> null, () -> new String[] {null, null}));
    vmcore.Reports.install(new GameReports());
  }
}
