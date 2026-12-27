# Cascadia scoring rules

Checked against the official rulebook, text and card pictures: alderac.com/wp-content/uploads/2021/08/Cascadia-Rules.pdf, pages 9 and 11.
Expansion: alderac.com/wp-content/uploads/2025/02/Cascadia_Landmarks_Rulebook.pdf.
Every row below is a test in `fixtures/rule_cases.json`.
In code elk is `wapiti` and a corridor is a habitat group.

| Animal | A | B | C | D |
|---|---|---|---|---|
| Bear | pairs only: 4, 11, 19, 27 for 1, 2, 3, 4+ pairs | 10 per group of 3 | group of 1, 2, 3: 2, 5, 8, plus 3 for having all three sizes | group of 2, 3, 4: 5, 8, 13 |
| Elk | straight lines of 1 to 4: 2, 5, 9, 13 | pictured shapes: 1, pair, triangle, diamond: 2, 5, 9, 13 | contiguous herd of 1 to 8+: 2, 4, 7, 10, 14, 18, 23, 28 | ring shape of 1 to 6: 2, 5, 8, 12, 16, 21 |
| Salmon | run of 1 to 7+: 2, 5, 8, 12, 16, 20, 25 | run of 1 to 5+: 2, 4, 9, 11, 17 | run of 3, 4, 5+: 10, 12, 15 | run of 3+: 1 per salmon plus 1 per adjacent animal token |
| Hawk | isolated hawks, 1 to 8+: 2, 5, 8, 11, 14, 18, 22, 26 | isolated hawks that also see another hawk, 2 to 8+: 5, 9, 12, 16, 20, 24, 28 | 3 per line of sight, adjacent hawks have none | pairs in sight, by animal types between them, no hawks: 1, 2, 3+ give 4, 7, 9 |
| Fox | 1 per unique adjacent animal type, other foxes included | adjacent pairs of other animals: 1, 2, 3 give 3, 5, 7 | size of the most common adjacent type, no foxes | fox pairs, adjacent pairs of other animals: 1 to 4 give 5, 7, 9, 11 |

- Salmon run: every salmon touches at most two others. A triangle of 3 is a run. A salmon touching three or more makes the whole group score 0.
- Line of sight runs straight through flat sides. Only another hawk blocks it.
- Each elk, and each hawk and fox in card D, counts once. The best split counts.
  For foxes the rulebook does not say so. The designer does: each fox can only be part of a single pair, and unless a card says otherwise, the scored wildlife cannot score twice (quoted by the developer).
- Corridor: 1 point per tile in the largest one, so a lone tile scores 1.
- Majority bonus, 1 player: 2 per habitat of 7 or more.
- Majority bonus, 2 players: 2 for the largest, 1 each on a tie.
- Majority bonus, 3 or more players: 3 and 1. Two tied for first: 2 each. Three or more tied for first: 1 each. Tied for second: 0.
- The base game has 1 to 4 players, the Landmarks expansion goes up to 6 without changing the majority rule, and adds cards E, F and G per animal.
- A gap without a tile does not block line of sight (developer, the rulebook only names hawks as blocking).
- The bear C bonus is earned once.
