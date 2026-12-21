// SPDX-License-Identifier: LicenseRef-Fan-Module-1.0 (see LICENSE): The Napoleonic Wars game code, not LGPL.
package napoleonicwars;

import VASSAL.build.GameModule;
import VASSAL.build.module.PlayerRoster;
import VASSAL.command.Command;

import java.awt.KeyboardFocusManager;
import java.awt.KeyEventDispatcher;

/**
 * Undo and Redo (core-rules "Undo and Redo"; vassal-base vbase.undo): every drag on a map, every piece command and
 * the set-up is recorded with whose step it was and whether it showed hidden information. Undo goes back over the
 * player's own steps only, never past dice, a card dealt or moved into or out of a hand; solo and hot-seat have no
 * limit. An undo is never logged; a refused one says why in this player's own chat.
 */
final class Steps {
  private Steps() { }

  static final vbase.undo.VassalSteps STEPS = new vbase.undo.VassalSteps(Steps::me);
  private static vbase.undo.UndoRedo buttons;
  private static KeyEventDispatcher keys;

  /** This player's side, or null when one person plays every side (solo, hot-seat): no limit. */
  static Object me() {
    final String s = PlayerRoster.getMySide();
    return s == null || s.isEmpty() || PlayerRoster.isSoloSide(s) ? null : s;
  }

  /** A step just made and sent (a drag, a piece command, the set-up, a roll). */
  static void record(Command c, String fallback, boolean revealed) {
    if (c == null || c.isNull()) return;
    STEPS.record(c, label(c, fallback), me(), revealed || handMove(c));
  }

  /** Whether the step moves a card into a hand window or out of one (hidden information). */
  static boolean handMove(Command c) {
    if (c instanceof VASSAL.command.MovePiece) {
      final VASSAL.command.MovePiece m = (VASSAL.command.MovePiece) c;
      if (hand(m.getNewMapId()) || hand(m.getOldMapId())) return true;
    }
    for (Command s : c.getSubCommands()) if (handMove(s)) return true;
    return false;
  }

  private static boolean hand(String mapId) {
    final VASSAL.build.module.Map m = mapId == null ? null : VASSAL.build.module.Map.getMapById(mapId);
    return m != null && m.getMapName().endsWith(" hand");
  }

  /** The step's first log line, for Undo's hover. */
  static String label(Command c, String fallback) {
    final String l = firstLine(c);
    return l == null ? fallback : l.replaceFirst("^\\*\\s*", "");
  }

  private static String firstLine(Command c) {
    if (c instanceof VASSAL.build.module.Chatter.DisplayText) return ((VASSAL.build.module.Chatter.DisplayText) c).getMessage();
    for (Command s : c.getSubCommands()) {
      final String l = firstLine(s);
      if (l != null) return l;
    }
    return null;
  }

  static final vbase.undo.UndoRedo.Host HOST = new vbase.undo.UndoRedo.Host() {
    @Override public boolean canUndo() { return STEPS.canUndo(); }
    @Override public String undoWhyNot() { return STEPS.undoWhyNot(); }
    @Override public void requestUndo() {
      if (STEPS.canUndo()) { STEPS.requestUndo(); return; }
      final String why = STEPS.undoWhyNot();
      if (why != null && !why.isEmpty() && STEPS.size() > 0) {
        GameModule.getGameModule().getChatter().show("- Undo: it stops at \u201c" + STEPS.lastLabel() + "\u201d. " + why);
      }
    }
    @Override public boolean canRedo() { return STEPS.canRedo(); }
    @Override public int redoSteps() { return STEPS.redoSteps(); }
    @Override public void requestRedo() { STEPS.requestRedo(); }
  };

  /** The Undo and Redo buttons on the toolbar, their keys, and Vassal's own Undo taken over. */
  static void install() {
    if (buttons != null) return;
    buttons = new vbase.undo.UndoRedo(HOST, vbase.undo.Texts.EN);
    STEPS.onChange(() -> buttons.refresh(STEPS.size(), STEPS.lastLabel()));
    if (GameModule.getGameModule().getToolBar() != null) GameModule.getGameModule().getToolBar().add(buttons.pair());
    keys = buttons.keys(GameModule.getGameModule().getPlayerWindow().getContentPane(),
                        () -> !GameModule.getGameModule().getGameState().isGameStarted(), w -> w != null, null);
    KeyboardFocusManager.getCurrentKeyboardFocusManager().addKeyEventDispatcher(keys);
    javax.swing.SwingUtilities.invokeLater(STEPS::claimVassalUndo);
  }

  static void uninstall() {
    if (keys != null) KeyboardFocusManager.getCurrentKeyboardFocusManager().removeKeyEventDispatcher(keys);
    keys = null;
  }
}
