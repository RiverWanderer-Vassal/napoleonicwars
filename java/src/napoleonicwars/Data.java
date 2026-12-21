// SPDX-License-Identifier: LicenseRef-Fan-Module-1.0 (see LICENSE): The Napoleonic Wars game code, not LGPL.
package napoleonicwars;

import java.util.HashMap;
import java.util.Map;

/** The game's data in the module (written by src/build.py): the places on the main map (data/places.txt). */
final class Data {
  private Data() { }

  private static Map<String, int[]> places;

  /** The point of a named place on the main map (a duchy, sea zone, track or box), or null. */
  static int[] point(String place) {
    if (places == null) {
      final Map<String, int[]> m = new HashMap<>();
      for (String l : Setup.read("data/places.txt")) {
        final String[] f = l.split("\\|");
        if (f.length == 3) m.put(f[0], new int[] {Integer.parseInt(f[1]), Integer.parseInt(f[2])});
      }
      places = m;
    }
    return places.get(place);
  }
}
