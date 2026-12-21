// SPDX-License-Identifier: LicenseRef-Fan-Module-1.0 (see LICENSE): The Napoleonic Wars game code, not LGPL.
package napoleonicwars;

import VASSAL.build.AbstractConfigurable;
import VASSAL.build.Buildable;
import VASSAL.build.GameModule;
import VASSAL.build.module.GameComponent;
import VASSAL.build.module.documentation.HelpFile;
import VASSAL.command.Command;

/**
 * Sample custom component: says hello in the chat when a game starts.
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
    GameReports.install();   // every game logged; Help > Report and the test report (core-rules, "Reporting")
    // the player's Discord status (core-rules, "Discord status"); a game adds turn(), bot() and so on
    vbase.discord.DiscordStatus.start(new vbase.discord.DiscordStatus.Host() {
      @Override public String name() { return GameModule.getGameModule().getGameName(); }
      @Override public String asset() { return "vassal"; }   // a game uses its own picture's key
      @Override public String turnBased() { return vbase.room.TurnBased.status(); }
    });
    // Fair Play dice and turn-based play (core-rules, "Fair Play dice", "Turn-based play"): the report id is the
    // module's label on the service. With no rules code, the side that moves keeps the move until it passes it
    // (Turn-based > Pass the move to...); a game with rules returns the side whose decision comes next.
    final String service = "TheNapoleonicWars";
    vbase.fair.FairPlay.start(() -> service);
    vbase.room.TurnBased.start(new vbase.room.TurnBased.Host() {
      @Override public String serviceModule() { return service; }
      @Override public String awaiting() {
        final String me = VASSAL.build.module.PlayerRoster.getMySide();
        return me == null || me.isEmpty() || VASSAL.build.module.PlayerRoster.isSoloSide(me) ? "France" : me;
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
    if (gameStarting) {
      final GameModule gm = GameModule.getGameModule();
      gm.warn("Welcome to " + gm.getGameName() + " v" + gm.getGameVersion());
    }
  }

  @Override
  public Command getRestoreCommand() { return null; }
}
