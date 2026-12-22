// SPDX-License-Identifier: LicenseRef-Fan-Module-1.0 (see LICENSE): The Napoleonic Wars game code, not LGPL.
package napoleonicwars;

import VASSAL.build.AbstractConfigurable;
import VASSAL.build.Buildable;
import VASSAL.build.GameModule;
import VASSAL.build.module.GameComponent;
import VASSAL.build.module.documentation.HelpFile;
import VASSAL.command.Command;

/**
 * The Napoleonic Wars' custom component: the Set-up window for a new game (Setup), Undo and Redo (Steps), the Fair
 * Play dice button (Dice), and the shared services every module has (About, reports, Discord, turn-based play).
 * build.py adds {@code <napoleonicwars.Welcome/>} to the buildFile only when this code is compiled, so the
 * module also builds and loads as plain VASSAL. Rules for custom code (see CLAUDE.md):
 * standard Java and Vassal's public API only (no sun.*, jdk.internal.*, com.sun.*), nothing Vassal marks
 * deprecated, nothing newer than the moduledata VassalVersion. build.sh checks the first two.
 */
public class Welcome extends AbstractConfigurable implements GameComponent {

  @Override public String[] getAttributeNames() { return new String[0]; }
  @Override public String[] getAttributeDescriptions() { return new String[0]; }
  @Override public Class<?>[] getAttributeTypes() { return new Class<?>[0]; }
  @Override public void setAttribute(String key, Object value) { }
  @Override public String getAttributeValueString(String key) { return null; }
  @Override public Class<?>[] getAllowableConfigureComponents() { return new Class<?>[0]; }
  @Override public HelpFile getHelpFile() { return null; }

  @Override
  public void addTo(Buildable parent) {
    GameModule.getGameModule().getGameState().addGameComponent(this);
    // VASSAL FIX, to be removed (core-rules, "Vassal fixes"): About, Mac Dock icon and name. First: on a Mac the
    // Player may restart itself under the module's name, and then nothing else is set up here.
    // The About (core-rules, "About"): the standard About pattern, in the place the system puts About.
    if (vbase.vassalfix.VassalFix.install(GameAbout::show)) return;
    Steps.install();          // Undo and Redo (core-rules, "Undo and Redo")
    Dice.install();           // the Roll dice button, Fair Play dice (core-rules, "Fair Play dice")
    GameReports.install();   // every game logged; Help > Report and the test report (core-rules, "Reporting")
    TnwDiscord.install();     // Discord status: scenario and turn (core-rules, "Discord status")
    // Fair Play dice and turn-based play (core-rules, "Fair Play dice", "Turn-based play"): the report id is the
    // module's label on the service. Until the turn engine comes (plan v0.2), the side that moves keeps the move
    // until it passes it (Turn-based > Pass the move to...).
    final String service = "TheNapoleonicWars";
    vbase.fair.FairPlay.start(new vbase.fair.FairPlay.Host() {
      @Override public String serviceModule() { return service; }
      @Override public String label() {
        final String sc = Setup.prop("Scenario");
        return sc.isEmpty() ? "The Napoleonic Wars" : "The Napoleonic Wars " + sc;
      }
    });
    vbase.room.TurnBased.start(new vbase.room.TurnBased.Host() {
      @Override public String serviceModule() { return service; }
      @Override public String awaiting() {
        final String me = VASSAL.build.module.PlayerRoster.getMySide();
        return me == null || me.isEmpty() || VASSAL.build.module.PlayerRoster.isSoloSide(me) ? "France" : me;
      }
      // the scenario for the room, Discord notes and "Anyone up for a game?" (core-rules, "Turn-based play")
      @Override public String label() {
        final String sc = Setup.prop("Scenario");
        for (final String[] f : Setup.scenarios()) if (f[0].equals(sc)) return f[1].replaceAll("\\s*\\(.*\\)$", "");   // "1805: the Campaign Game"
        return sc.isEmpty() ? "The Napoleonic Wars" : sc;
      }
      // only the sides in play in this scenario and player count (4.3, 4.31; Playbook 3): the ask ends once all are in
      @Override public java.util.List<String> sides() {
        int n = 0;
        try { n = Integer.parseInt(Setup.prop("Players")); } catch (NumberFormatException ignored) { }
        return Setup.sides(Setup.prop("Scenario"), n);
      }
    });
    // The pending-moves badge (core-rules, "Pending-moves badge"): a preference, asked once for all the player's modules;
    // the key is the module's release key (release.key in module.json, else the report id in lower case)
    vbase.badge.PendingBadge.start(() -> "napoleonicwars");
    // Sealed choices (core-rules, "Sealed choices"): a game whose rules have secret simultaneous choices seals them; the
    // example only reports each opened choice in the chat log.
    vbase.sealed.Sealed.start((what, side, text, ok) -> {
      final GameModule gm = GameModule.getGameModule();
      if (gm.getChatter() != null) gm.getChatter().show("* " + side + " (" + what + "): " + text);
    });
  }

  @Override
  public void removeFrom(Buildable parent) {
    GameModule.getGameModule().getGameState().removeGameComponent(this);
    vmcore.Reports.uninstall();
    vbase.discord.DiscordStatus.stop();
    Steps.uninstall();
    vbase.badge.PendingBadge.stop();
  }

  /** The map buttons and hand windows are set up once, at the first game (core-rules, "Map buttons and hand windows"). */
  private boolean mapsDone;

  @Override
  public void setup(boolean gameStarting) {
    if (gameStarting && !mapsDone) {
      mapsDone = true;
      for (VASSAL.build.module.Map m : GameModule.getGameModule().getAllDescendantComponentsOf(VASSAL.build.module.Map.class)) {
        if (m instanceof VASSAL.build.module.PrivateMap) vbase.ui.HandWindows.manage(m, "napoleonicwars");   // hands: placed and sized freely
        else vbase.ui.MapButtons.add(m, null);                                                         // zoom in, out, whole map
      }
    }
    Steps.STEPS.clear();      // a new, loaded or closed game: nothing to undo or redo
    if (gameStarting && !java.awt.GraphicsEnvironment.isHeadless() && !Boolean.getBoolean("vmcore.test")
        && !Boolean.getBoolean("vbase.test")) {
      // a new game: the Set-up window once the table is drawn (a loaded game has pieces out of the pool: no window)
      javax.swing.SwingUtilities.invokeLater(Setup::offer);
    }
  }

  @Override
  public Command getRestoreCommand() { return null; }
}
