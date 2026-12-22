// SPDX-License-Identifier: LicenseRef-Fan-Module-1.0 (see LICENSE): The Napoleonic Wars game code, not LGPL.
package napoleonicwars;

import VASSAL.build.GameModule;
import VASSAL.build.module.Chatter;
import VASSAL.build.module.Map;
import VASSAL.build.module.map.DrawPile;
import VASSAL.build.module.properties.MutableProperty;
import VASSAL.build.widget.PieceSlot;
import VASSAL.command.ChangeTracker;
import VASSAL.command.Command;
import VASSAL.command.NullCommand;
import VASSAL.counters.BasicPiece;
import VASSAL.counters.Decorator;
import VASSAL.counters.Deck;
import VASSAL.counters.Embellishment;
import VASSAL.counters.GamePiece;
import VASSAL.counters.PieceCloner;
import VASSAL.counters.Stack;

import java.awt.Point;
import java.io.BufferedReader;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import javax.swing.JOptionPane;

/**
 * A new game's Set-up window: the scenario (the 1805 Campaign Game, rules 4; 1812 and 1813, Playbook 3) and the
 * number of players (4.3). OK takes the scenario's pieces out of the Force Pool to their places (scenarios/&lt;key&gt;.txt,
 * written by src/build.py), shuffles the Draw Pile and deals each nation's hand (4.4), and logs every step.
 */
final class Setup {
  private Setup() { }

  static final String MAIN = "Europe", POOL = "Force Pool";

  /** [key, title, player counts] of each scenario, from scenarios/index.txt. */
  static List<String[]> scenarios() {
    final List<String[]> out = new ArrayList<>();
    for (String l : read("scenarios/index.txt")) {
      final String[] f = l.split("\\|", -1);
      if (f.length == 3) out.add(f);
    }
    return out;
  }

  /** Who plays what (4.3, 4.31; Playbook 3, Special Rules): the seats for a scenario and number of players. */
  /** Who plays what (4.3, 4.31; Playbook 3), each seat named as its side in the roster (module.json sides). */
  static List<String> seats(String scenario, int players) {
    if ("1812".equals(scenario)) {
      return players == 3
        ? List.of("Imperial (1812): France, Austria, Prussia, with Denmark", "Britain, with Spain and Sweden",
                  "Russia, on the Coalition's team")
        : List.of("Imperial (1812): France, Austria, Prussia, with Denmark",
                  "Coalition (1812, two players): Britain, Russia, with Spain and Sweden");
    }
    if ("1813".equals(scenario)) {
      return players == 3
        // Austria is neutral until its first impulse, then joins under the British player's command (Playbook 3, 1813 rule 1)
        ? List.of("France, with Denmark", "Britain and Austria (1813), with Spain",
                  "Russia and Prussia (1813), with Sweden, on the Coalition's team")
        : List.of("France, with Denmark",
                  "Coalition (1813, two players): Britain, Russia, Prussia, with Spain and Sweden, and Austria once it joins");
    }
    switch (players) {
      case 2: return List.of("France", "Coalition (1805, two players): Britain, Russia and Austria");
      case 3: return List.of("France", "Britain", "Russia and Austria (1805)");
      case 4: return List.of("France", "Britain", "Austria", "Russia (Prussia a Proxy)");
      default: return List.of("France", "Britain", "Austria", "Russia", "Prussia");
    }
  }

  /** The roster sides in play (module.json sides) for a scenario and number of players: each seat's side name, the
   *  part before its description. Before set-up (no scenario yet), the five Major Powers (4.3). */
  static List<String> sides(String scenario, int players) {
    if (scenario == null || scenario.isEmpty() || players < 2) return List.of("France", "Britain", "Austria", "Russia", "Prussia");
    final List<String> out = new java.util.ArrayList<>();
    for (final String seat : seats(scenario, players)) {
      String n = (seat.contains(":") ? seat.split(":", 2) : seat.split(",", 2))[0].trim();   // "Coalition (1805, two players): ..."
      if (n.endsWith(")") && !n.matches(".*\\(18\\d\\d.*")) n = n.substring(0, n.indexOf(" (")).trim();   // "Russia (Prussia a Proxy)"
      out.add(n);
    }
    return out;
  }

  /** True if nothing has been taken out of the Force Pool yet (a new game). */
  static boolean tableEmpty() {
    final Map m = findMap(MAIN);
    return m == null || m.getPieces().length == 0;
  }

  /** The Set-up window, when a new game starts. */
  static void offer() {
    if (!tableEmpty()) return;
    final List<String[]> sc = scenarios();
    final javax.swing.JComboBox<String> box = new javax.swing.JComboBox<>();
    for (String[] s : sc) box.addItem(s[1]);
    final javax.swing.JComboBox<String> count = new javax.swing.JComboBox<>();
    final javax.swing.JLabel who = new javax.swing.JLabel();
    final Runnable fill = () -> {
      final String[] s = sc.get(Math.max(0, box.getSelectedIndex()));
      final Object was = count.getSelectedItem();
      count.removeAllItems();
      final String[] ns = s[2].split(",");
      for (int i = ns.length - 1; i >= 0; i--) count.addItem(ns[i] + " players");
      if (was != null) count.setSelectedItem(was);
    };
    final Runnable seats = () -> {
      final String[] s = sc.get(Math.max(0, box.getSelectedIndex()));
      final Object c = count.getSelectedItem();
      final int n = c == null ? 2 : Integer.parseInt(c.toString().split(" ")[0]);
      final StringBuilder b = new StringBuilder("<html>");
      int i = 1;
      for (String seat : seats(s[0], n)) b.append("Player ").append(i++).append(": ").append(seat).append("<br>");
      who.setText(b.append("</html>").toString());
    };
    box.addActionListener(e -> { fill.run(); seats.run(); });
    count.addActionListener(e -> seats.run());
    fill.run();
    seats.run();
    final javax.swing.JPanel panel = new javax.swing.JPanel();
    panel.setLayout(new javax.swing.BoxLayout(panel, javax.swing.BoxLayout.Y_AXIS));
    for (javax.swing.JComponent jc : new javax.swing.JComponent[] {
           new javax.swing.JLabel("<html><b>Scenario</b></html>"), box,
           new javax.swing.JLabel("<html><br><b>Players</b> (rules 4.3)</html>"), count,
           new javax.swing.JLabel(" "), who}) {
      jc.setAlignmentX(0f);
      panel.add(jc);
    }
    final int ok = JOptionPane.showConfirmDialog(GameModule.getGameModule().getPlayerWindow(), panel,
      "New game: The Napoleonic Wars", JOptionPane.OK_CANCEL_OPTION, JOptionPane.PLAIN_MESSAGE);
    if (ok != JOptionPane.OK_OPTION) return;
    final String key = sc.get(Math.max(0, box.getSelectedIndex()))[0];
    final int players = Integer.parseInt(String.valueOf(count.getSelectedItem()).split(" ")[0]);
    final Command c = run(key, players);
    GameModule.getGameModule().sendAndLog(c);
    Steps.record(c, "the set-up", true);
  }

  /** Sets up a scenario for a number of players on this table; returns the Command that repeats it for the others. */
  static Command run(String key, int players) {
    final GameModule gm = GameModule.getGameModule();
    final Map main = findMap(MAIN);
    Command c = new NullCommand();
    int placed = 0, cards = 0;
    final Set<GamePiece> taken = new HashSet<>();
    c = c.append(set("Players", String.valueOf(players)));
    c = c.append(say(players + " players: " + String.join("; ", seats(key, players)) + "."));
    c = c.append(shuffle("Draw Pile"));
    for (String line : read("scenarios/" + key + ".txt")) {
      final String[] f = line.split("\\|", -1);
      switch (f[0]) {
        case "L":
          c = c.append(say(line.substring(2)));
          break;
        case "V":
          c = c.append(set(f[1], f[2]));
          break;
        case "P": {
          if (!forPlayers(f[1], players)) break;
          final GamePiece p = take(f[5], taken);
          if (p == null) throw new IllegalStateException("set-up: no " + f[5] + " left");
          taken.add(p);
          c = c.append(side(p, Integer.parseInt(f[6])));
          c = c.append(main.placeOrMerge(p, new Point(Integer.parseInt(f[3]), Integer.parseInt(f[4]))));
          placed++;
          break;
        }
        case "A": {
          final GamePiece card = topCard("Draw Pile", Integer.parseInt(f[1]));
          if (card == null) break;
          final int[] at = Data.point("Active Events");
          c = c.append(main.placeOrMerge(card, new Point(at[0], at[1])));
          c = c.append(say(name(card) + " is in effect (Active Events)."));
          break;
        }
        case "D": {
          if (!forPlayers(f[1], players)) break;
          final int n = Integer.parseInt(f[3]);
          for (int i = 0; i < n; i++) {
            final GamePiece card = topCard("Draw Pile", 0);
            if (card == null) break;
            c = c.append(deal(card, f[2], i));
            cards++;
          }
          c = c.append(say(f[2].replace(" hand", "") + " is dealt " + n + (n == 1 ? " card" : " cards") + " (4.4)."));
          break;
        }
        default:
          break;
      }
    }
    c = c.append(say("Set-up done: " + placed + " pieces placed from the Force Pool, " + cards + " cards dealt."));
    return c;
  }

  private static boolean forPlayers(String cond, int players) {
    return cond.isEmpty() || Arrays.asList(cond.split(",")).contains(String.valueOf(players));
  }

  /** A piece of that name from the Force Pool not yet taken, else a new one from the Markers window (game markers). */
  private static GamePiece take(String name, Set<GamePiece> taken) {
    for (GamePiece p : pieces(findMap(POOL))) {
      if (name.equals(name(p)) && !taken.contains(p)) return p;
    }
    for (PieceSlot s : GameModule.getGameModule().getAllDescendantComponentsOf(PieceSlot.class)) {
      if (!(s instanceof VASSAL.build.widget.CardSlot) && name.equals(s.getConfigureName())) {
        return PieceCloner.getInstance().clonePiece(s.getPiece());
      }
    }
    return null;
  }

  /** Turns a two-sided piece to its side'th picture (1: front) without the piece's own "flips" report. */
  static Command side(GamePiece p, int side) {
    final GamePiece outer = Decorator.getOutermost(p);
    for (GamePiece g = outer; g instanceof Decorator; g = ((Decorator) g).getInner()) {
      if (g instanceof Embellishment && "Side".equals(((Embellishment) g).getLayerName())) {
        final Embellishment e = (Embellishment) g;
        if (e.getValue() == side - 1) return new NullCommand();
        if (outer.getMap() == null) { e.setValue(side - 1); return new NullCommand(); }
        final ChangeTracker t = new ChangeTracker(outer);
        e.setValue(side - 1);
        return t.getChangeCommand();
      }
    }
    return new NullCommand();
  }

  /** The top card of a pile, or the card of that number in it (number &gt; 0). */
  private static GamePiece topCard(String pile, int number) {
    final DrawPile d = DrawPile.findDrawPile(pile);
    final Deck deck = d == null ? null : d.getDeck();
    if (deck == null || deck.getPieceCount() == 0) return null;
    if (number <= 0) return deck.getPieceAt(deck.getPieceCount() - 1);
    for (GamePiece p : deck.asList()) {
      if (String.valueOf(number).equals(String.valueOf(p.getProperty("Number")))) return p;
    }
    return null;
  }

  /** A card into a Power's hand window (its i'th slot) or onto a minor's face-down hand deck on the map. */
  private static Command deal(GamePiece card, String where, int i) {
    final DrawPile pile = DrawPile.findDrawPile(where);
    if (pile != null) return pile.addToContents(card);
    final Map hand = findMap(where);
    if (hand == null) throw new IllegalStateException("set-up: no hand " + where);
    return hand.placeOrMerge(card, new Point(150 + i * 215, 200));
  }

  private static Command shuffle(String pile) {
    final DrawPile d = DrawPile.findDrawPile(pile);
    if (d == null || d.getDeck() == null) return new NullCommand();
    final Command s = d.getDeck().shuffle();
    return s == null ? new NullCommand() : s;
  }

  // ------------------------------------------------------------------ helpers

  static String name(GamePiece p) { return String.valueOf(p.getProperty(BasicPiece.BASIC_NAME)); }

  static List<GamePiece> pieces(Map m) {
    final List<GamePiece> out = new ArrayList<>();
    if (m == null) return out;
    for (GamePiece p : m.getPieces()) {
      if (p instanceof Stack) out.addAll(((Stack) p).asList()); else out.add(p);
    }
    return out;
  }

  static Map findMap(String name) {
    for (Map m : Map.getMapList()) if (name.equals(m.getMapName())) return m;
    return null;
  }

  static String prop(String name) {
    final MutableProperty p = GameModule.getGameModule().getMutableProperty(name);
    return p == null || p.getPropertyValue() == null ? "" : p.getPropertyValue();
  }

  static Command set(String name, String value) {
    final MutableProperty p = GameModule.getGameModule().getMutableProperty(name);
    if (p == null || value.equals(p.getPropertyValue())) return new NullCommand();
    return p.setPropertyValue(value);
  }

  /** A line in every player's chat log, shown here at once. */
  static Command say(String text) {
    final Chatter chat = GameModule.getGameModule().getChatter();
    final Command c = new Chatter.DisplayText(chat, "* " + text);
    c.execute();
    return c;
  }

  static List<String> read(String entry) {
    final List<String> out = new ArrayList<>();
    try (InputStream in = GameModule.getGameModule().getDataArchive().getInputStream(entry);
         BufferedReader r = new BufferedReader(new InputStreamReader(in, StandardCharsets.UTF_8))) {
      String l;
      while ((l = r.readLine()) != null) if (!l.isEmpty()) out.add(l);
    }
    catch (java.io.IOException e) {
      throw new IllegalStateException("cannot read " + entry + " from the module", e);
    }
    return out;
  }
}
