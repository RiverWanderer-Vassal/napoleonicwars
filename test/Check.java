// SPDX-License-Identifier: LicenseRef-Fan-Module-1.0 (see LICENSE): The Napoleonic Wars game code, not LGPL.
import VASSAL.build.GameModule;
import VASSAL.counters.GamePiece;

import java.awt.event.KeyEvent;

/**
 * The game's own headless checks (game file: edit freely). The shared helpers (find, key, loc, expect,
 * logged...) are in VassalTest.java, a core file. Add a check here for every command you add to build.py,
 * with logged(...) for its chat line.
 */
public class Check extends VassalTest {

  public static void main(String[] a) { VassalTest.main(a, Check::run); }

  static void run(GameModule gm) {
    expect("units on the map", all().size(), 6);

    final GamePiece inf = find("Blue 1st Inf");
    expect("Blue 1st Inf starts in", loc(inf), "B2");

    // a move by hand is logged from and to (the Example's places are grid squares; a real game names places)
    final GamePiece inf2 = find("Blue 2nd Inf");
    final String from = loc(inf2);
    final java.awt.Point start = inf2.getPosition();
    final java.awt.Point next = new java.awt.Point(start.x + 100, start.y);
    final String to = map.locationName(next);
    expect("move is logged", move(inf2, next), "* Blue 2nd Inf moves from " + from + " to " + to + " *");
    final java.awt.Point shuffle = new java.awt.Point(next.x + 5, next.y + 5);
    final String where = "start " + start + " (" + from + "), next " + next + " (" + to + "), piece now "
      + inf2.getPosition() + " (" + loc(inf2) + "), shuffle " + shuffle + " (" + map.locationName(shuffle) + ")";
    final String shuffled = move(inf2, shuffle);
    expect("a shuffle within one place is not logged", shuffled, "");
    // CI on PR 16 once logged this shuffle as E2 to F2 (not reproduced in 12 local runs): print the positions if it recurs
    if (!shuffled.isEmpty()) System.out.println("     positions: " + where);
    move(inf2, start);
    logged("flip", key(inf, KeyEvent.VK_F), "flips Blue 1st Inf");
    expect("flipped", inf.getName(), "Blue 1st Inf (reduced)");
    key(inf, KeyEvent.VK_F);
    expect("flipped back", inf.getName(), "Blue 1st Inf");

    key(inf, KeyEvent.VK_E);
    expect("1st eliminated unit", loc(inf), "Eliminated 1");
    final GamePiece cav = find("Red 1st Cav");
    logged("elimination", key(cav, KeyEvent.VK_E), "eliminates Red 1st Cav");
    expect("2nd eliminated unit fills the next slot", loc(cav), "Eliminated 2");

    final boolean custom = gm.getComponentsOf(VASSAL.build.AbstractConfigurable.class).stream()
      .anyMatch(c -> c.getClass().getName().endsWith(".Welcome"));
    expect("custom code loaded from the module", custom, !"false".equals(System.getProperty("expect.custom")));
  }
}
