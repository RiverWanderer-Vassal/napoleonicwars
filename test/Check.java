// SPDX-License-Identifier: LicenseRef-Fan-Module-1.0 (see LICENSE): The Napoleonic Wars game code, not LGPL.
import VASSAL.build.GameModule;
import VASSAL.counters.GamePiece;

import java.awt.event.KeyEvent;

/**
 * The game's own headless checks (game file). The shared helpers (find, key, loc, expect, logged...) are in
 * VassalTest.java, a core file.
 */
public class Check extends VassalTest {

  public static void main(String[] a) { VassalTest.main(a, Check::run); }

  static int count(String nameStart) {
    int n = 0;
    for (GamePiece p : all()) if (String.valueOf(p.getProperty("BasicName")).startsWith(nameStart)) n++;
    return n;
  }

  /** Runs the custom code's Setup.run(scenario, players) on the EDT and sends it, as the Set-up window does. */
  static void setUp(GameModule gm, String scenario, int players) {
    try {
      final Class<?> c = gm.getDataArchive().loadClass("napoleonicwars.Setup");
      final java.lang.reflect.Method m = c.getDeclaredMethod("run", String.class, int.class);
      m.setAccessible(true);
      javax.swing.SwingUtilities.invokeAndWait(() -> {
        try { gm.sendAndLog((VASSAL.command.Command) m.invoke(null, scenario, players)); }
        catch (Exception e) { throw new RuntimeException(e); }
      });
      for (int i = 0; i < 5; i++) { javax.swing.SwingUtilities.invokeAndWait(() -> { }); Thread.sleep(50); }
    }
    catch (Exception e) { throw new RuntimeException(e); }
  }

  static void run(GameModule gm) {
    final boolean custom = gm.getComponentsOf(VASSAL.build.AbstractConfigurable.class).stream()
      .anyMatch(c -> c.getClass().getName().endsWith(".Welcome"));
    expect("custom code loaded from the module", custom, !"false".equals(System.getProperty("expect.custom")));
    // by hand: TEST_PROPS="-Dcheck.poolsnap=out/pool.png" ./build.sh draws the Force Pool window to a picture
    final String poolSnap = System.getProperty("check.poolsnap");
    if (poolSnap != null) {
      final VASSAL.build.module.Map main = map;
      map = VASSAL.build.module.Map.getMapById("Force Pool");
      if (map == null) for (VASSAL.build.module.Map m : gm.getComponentsOf(VASSAL.build.module.Map.class))
        if ("Force Pool".equals(m.getMapName())) map = m;
      try { snapshot(poolSnap); } catch (Exception e) { throw new RuntimeException(e); }
      map = main;
    }
    if (!custom) return;   // every counter waits in the Force Pool until the Set-up window places them
    expect("a new game starts with no leader on the map (all wait in the Force Pool)", count("Napoleon"), 0);
    // by hand: TEST_PROPS="-Dcheck.scenario=1812 -Dcheck.players=2" ./build.sh sets up another scenario on the
    // empty table and checks that every piece it names is found (Playbook 3)
    final String other = System.getProperty("check.scenario");
    if (other != null) {
      setUp(gm, other, Integer.getInteger("check.players", 2));
      System.out.println("ok   " + other + " set up: Napoleon in " + loc(find("Napoleon")));
      return;
    }
    // "Anyone up for a game?" asks for the sides in play (TurnBased.Host.sides): each seat is a roster side
    try {
      final Class<?> c = gm.getDataArchive().loadClass("napoleonicwars.Setup");
      final java.lang.reflect.Method sides = c.getDeclaredMethod("sides", String.class, int.class);
      sides.setAccessible(true);
      final java.util.List<String> roster = java.util.Arrays.asList(gm.getPlayerRoster().getUntranslatedSides());
      for (Object[] k : new Object[][] {{"1805", 2}, {"1805", 3}, {"1805", 4}, {"1805", 5}, {"1812", 2}, {"1812", 3}, {"1813", 2}, {"1813", 3}}) {
        @SuppressWarnings("unchecked") final java.util.List<String> got = (java.util.List<String>) sides.invoke(null, k[0], k[1]);
        expect("sides in play, " + k[0] + " with " + k[1] + " players, are roster sides: " + got,
          got.size() == (Integer) k[1] && roster.containsAll(got), true);
      }
    }
    catch (ReflectiveOperationException e) { throw new RuntimeException(e); }
    setUp(gm, "1805", 5);
    // the 1805 set-up (4.1, 4.2): leaders, Squadrons, Consuls and markers where the HQ Displays and Control Chart say
    expect("Napoleon starts in", loc(find("Napoleon")), "Artois");
    expect("Kutuzov starts in", loc(find("Kutuzov")), "Grodno");
    expect("Gustavus starts in", loc(find("Gustavus")), "Stockholm");
    expect("the Spanish Consul starts in", loc(find("Spanish Consul")), "French Pact");
    expect("the Ottoman Consul starts in", loc(find("Ottoman Consul")), "Unaligned (Austrian row)");
    expect("the French Keys start on", loc(find("French Keys")), "Key 13");
    expect("the Turn marker starts on", loc(find("Turn")), "Turn 1 (1805-06)");
    expect("the Impulse marker starts on", loc(find("Impulse")), "Movement Track: France");
    expect("French squadrons at sea and in Port", count("French squadron"), 7);
    expect("British squadrons", count("British squadron"), 9);

    // a move is logged from duchy to duchy, by name
    final GamePiece nap = find("Napoleon");
    final java.awt.Point start = nap.getPosition();
    final java.awt.Point picardy = new java.awt.Point(1497, 1570);   // Picardy, beside Artois (src/data/map.json)
    expect("move is logged", move(nap, picardy), "* Napoleon moves from Artois to Picardy *");
    move(nap, start);

    // flipping: a leader to his Unit side, a Squadron in and out of Port
    logged("flip", key(nap, KeyEvent.VK_F), "flips Napoleon to Napoleon (as a Unit)");
    key(nap, KeyEvent.VK_F);
    expect("flipped back", nap.getName(), "Napoleon");
  }
}
