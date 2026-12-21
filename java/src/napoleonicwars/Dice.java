// SPDX-License-Identifier: LicenseRef-Fan-Module-1.0 (see LICENSE): The Napoleonic Wars game code, not LGPL.
package napoleonicwars;

import VASSAL.build.GameModule;
import VASSAL.build.module.PlayerRoster;
import VASSAL.command.Command;

import javax.swing.JButton;
import javax.swing.JOptionPane;

/**
 * The Roll dice button (core-rules "Fair Play dice"): asks how many dice and what for, rolls them through Fair Play
 * (secured in a game between computers, here otherwise) and logs the faces, the total and the roll's note. A roll is
 * a reveal for Undo: never taken back.
 */
final class Dice {
  private Dice() { }

  private static JButton button;

  static void install() {
    if (button != null || GameModule.getGameModule().getToolBar() == null) return;
    button = new JButton("Roll dice");
    button.setToolTipText("Roll dice: asks how many and what for (Fair Play dice in a game between computers)");
    button.addActionListener(e -> ask());
    GameModule.getGameModule().getToolBar().add(button);
  }

  static void ask() {
    final javax.swing.JSpinner n = new javax.swing.JSpinner(new javax.swing.SpinnerNumberModel(1, 1, 30, 1));
    final javax.swing.JTextField what = new javax.swing.JTextField(24);
    final javax.swing.JPanel p = new javax.swing.JPanel(new java.awt.GridLayout(0, 1, 2, 2));
    p.add(new javax.swing.JLabel("How many dice?"));
    p.add(n);
    p.add(new javax.swing.JLabel("What for? (shown in the log)"));
    p.add(what);
    if (JOptionPane.showConfirmDialog(GameModule.getGameModule().getPlayerWindow(), p, "Roll dice",
          JOptionPane.OK_CANCEL_OPTION, JOptionPane.PLAIN_MESSAGE) != JOptionPane.OK_OPTION) return;
    final Command c = roll((Integer) n.getValue(), what.getText().trim());
    GameModule.getGameModule().sendAndLog(c);
  }

  /** Rolls count dice for a purpose; the Command carries the roll's record and the log line. */
  static Command roll(int count, String purpose) {
    final String side = PlayerRoster.getMySide() == null || PlayerRoster.getMySide().isEmpty() ? "Observer" : PlayerRoster.getMySide();
    final String what = purpose.isEmpty() ? count + (count == 1 ? " die" : " dice") : purpose;
    final vbase.fair.FairPlay.Roll r = vbase.fair.FairPlay.roll(what, count, 6);
    final StringBuilder faces = new StringBuilder();
    for (int f : r.faces) faces.append(faces.length() == 0 ? "" : ", ").append(f);
    final String line = side + " rolls " + count + (count == 1 ? " die" : " dice") + (purpose.isEmpty() ? "" : " (" + purpose + ")")
      + ": " + faces + (count > 1 ? " (total " + r.total() + ")" : "") + (r.note.isEmpty() ? "" : ". " + r.note);
    final Command c = r.command.append(Setup.say(line));
    Steps.record(c, line, true);
    return c;
  }
}
