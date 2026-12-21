// SPDX-License-Identifier: LicenseRef-Fan-Module-1.0 (see LICENSE): The Napoleonic Wars game code, not LGPL.
package napoleonicwars;

import java.io.InputStream;
import java.nio.charset.StandardCharsets;

import VASSAL.build.GameModule;
import vbase.about.About;
import vbase.about.Privacy;

/**
 * The module's About (core-rules, "About"; vassal-base docs/about.md): picture, heading, the publisher's notice with
 * its policy linked, Credits, Find a copy, Licence and Privacy. Fill in the game's own names and links below; a box
 * cover per game box (base game and expansions) in {@link #spec}.
 */
final class GameAbout {
  private GameAbout() { }

  /** The designer, as the rule book credits them ("Ed Beach"); empty: none. */
  static final String DESIGNER = "";
  /** The publisher as its notices name it ("GMT Games"); empty: no notice (the example game has none). */
  static final String PUBLISHER = "GMT Games";
  /** The publisher's fan or electronic-module policy, and its page; null when it has published none. */
  static final String POLICY_NAME = "Fan Creation Policy";
  static final String POLICY_URL = "https://www.gmtgames.com/t-licensing.aspx";
  /** The publisher's page for the game (About > Find a copy); null in a Guest build or when it has none. */
  static final String FIND_COPY = null;
  /** Who makes and runs the modules, for the Privacy page. */
  static final String MAKER = "RiverWanderer-Vassal";
  /** The Privacy page's date: change it with its text. */
  static final String PRIVACY_UPDATED = "13 December 2026";

  /** Opens the About (Help > About; the Mac application menu's About). */
  static void show() { About.show(null, spec()); }

  static About.Spec spec() {
    final GameModule gm = GameModule.getGameModule();
    final String game = gm.getGameName();
    final About.Spec s = new About.Spec()
      .name(gm.getLocalizedGameName())
      .picture(About.image("about.png"))   // art, title and version only: no other words in the picture
      .heading(About.heading(DESIGNER, game))
      .credits(text("CREDITS.txt"))
      .findCopy(FIND_COPY)
      .licence(raw("LICENSE.txt"))
      // only the features this module really has (the template has them all)
      .privacy(Privacy.html(MAKER, Privacy.all(), PRIVACY_UPDATED));
    if (!PUBLISHER.isEmpty()) s.notice(About.notice(PUBLISHER, POLICY_NAME, POLICY_URL, game, DESIGNER));
    // a box cover: s.box(vbase.about.Box.rect(x, y, w, h, "<publisher's page>", "<box name>").lift(About.image("box.png"), cx, cy, h, deg));
    return s;
  }

  /** A text file of the module, or null. */
  static String raw(String file) {
    try (InputStream in = GameModule.getGameModule().getDataArchive().getInputStream(file)) {
      return new String(in.readAllBytes(), StandardCharsets.UTF_8);
    }
    catch (Exception e) {
      return null;
    }
  }

  /** A text file of the module as HTML paragraphs, or null. */
  static String text(String file) {
    final String t = raw(file);
    if (t == null) return null;
    final StringBuilder b = new StringBuilder();
    for (final String p : t.replace("\r", "").trim().split("\n\\s*\n")) {
      b.append("<p>").append(p.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("\n", "<br>")).append("</p>");
    }
    return b.toString();
  }
}
