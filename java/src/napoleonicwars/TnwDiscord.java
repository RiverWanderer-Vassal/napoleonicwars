// SPDX-License-Identifier: LicenseRef-Fan-Module-1.0 (see LICENSE): The Napoleonic Wars game code, not LGPL.
package napoleonicwars;

import VASSAL.build.GameModule;
import VASSAL.build.module.properties.MutableProperty;

/**
 * The player's Discord status (core-rules "Discord status"; vassal-base docs/discord.md): "The Napoleonic Wars", the
 * scenario, and the turn with its years as the Turn Track prints them (Turn 1 1805-06 ... Turn 6 1815). The picture
 * is the asset "napoleonicwars" in the shared "Vassal" Discord application (Mark uploads it).
 */
final class TnwDiscord {
  private TnwDiscord() { }

  /** The years of each turn (the Turn Track on the map). */
  static final String[] YEARS = {"", "1805-06", "1807-08", "1809-10", "1811-12", "1813-14", "1815"};

  static void install() {
    vbase.discord.DiscordStatus.start(new vbase.discord.DiscordStatus.Host() {
      @Override public String name() { return "The Napoleonic Wars"; }
      @Override public String asset() { return "napoleonicwars"; }
      @Override public String details() {
        final String s = Setup.prop("Scenario");
        return s.isEmpty() ? name() : name() + ": " + s;
      }
      @Override public boolean settingUp() { return Setup.prop("Scenario").isEmpty(); }
      @Override public String turnBased() { return vbase.room.TurnBased.status(); }
      @Override public String turn() {
        int t = 0;
        try { t = Integer.parseInt(Setup.prop("Turn")); } catch (NumberFormatException e) { return null; }
        return "Turn " + t + (t >= 1 && t < YEARS.length ? " (" + YEARS[t] + ")" : "");
      }
    });
    // any change of scenario or turn, here or from another player, refreshes the status
    for (String n : new String[] {"Scenario", "Turn"}) {
      final MutableProperty p = GameModule.getGameModule().getMutableProperty(n);
      if (p != null) p.addMutablePropertyChangeListener(e -> vbase.discord.DiscordStatus.changed());
    }
  }
}
