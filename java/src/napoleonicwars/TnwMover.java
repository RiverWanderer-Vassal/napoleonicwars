// SPDX-License-Identifier: LicenseRef-Fan-Module-1.0 (see LICENSE): The Napoleonic Wars game code, not LGPL.
package napoleonicwars;

import VASSAL.build.module.Map;
import VASSAL.build.module.map.PieceMover;
import VASSAL.command.Command;

import java.awt.Point;

/** Vassal's own mover on every map, with each drop recorded for Undo (Steps): moves stay free until the rules come. */
public class TnwMover extends PieceMover {
  @Override
  public Command movePieces(Map map, Point p) {
    final Command c = super.movePieces(map, p);
    if (c != null && !c.isNull()) Steps.record(c, "a move", false);
    return c;
  }
}
