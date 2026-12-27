import {expect, test, describe} from "vitest";
import {calcBonusScores, calcPlayerDisplayScores} from "../../../../ui/common/utils/score_utils";
import {range} from "lodash";
import {scoreDetections} from "../../../../services/scoring/scoreBoard";
import {makeDetections} from "../../../../testHelpers/makeDetections";
import {ScoreCard} from "../../../../types/cascadiaDomain";



describe('calcBonusScores', () => {
    test.each([
        1,
        2,
        3,
        4,
        5,
        6,
    ])("Returned list is same length as input list for length=%i", (length: number) => {
        const scores = range(length);
        const bonusScores = calcBonusScores(scores);

        expect(bonusScores.length).toEqual(length);
    });


    test.each([
        [0, 0],
        [5, 0],
        [6, 0],
        [7, 2],
        [8, 2],
        [9, 2],
    ])("Correct bonus score is calculated for single player game score=%i expected=%i", (score: number, expectedBonus: number) => {
        const bonusScores = calcBonusScores([score]);

        expect(bonusScores).toEqual([expectedBonus]);
    });

    test.each([
        [[0, 0], [0, 0]],
        [[1, 0], [2, 0]],
        [[0, 2], [0, 2]],
        [[3, 3], [1, 1]],
    ])("Correct bonus score is calculated for 2 players game score=%i expected=%i", (scores: number[], expectedBonuses: number[]) => {
        const bonusScores = calcBonusScores(scores);

        expect(bonusScores).toEqual(expectedBonuses);
    });

    test.each([
        [[0, 0, 0], [0, 0, 0]], // No one has any scores in the tiles
        [[2, 9, 3], [0, 3, 1]],  // All players have a unique score
        [[1, 0, 0], [3, 0, 0]], // 1 player with score but others have no score
        [[5, 3, 0], [3, 1, 0]], // 1st place and 2nd place have score but 3rd place has no score
        [[4, 4, 9], [0, 0, 3]], // 2nd place is tied then no score for 2nd places
        [[7, 7, 7], [1, 1, 1]], // all players are tied for 1st place
        [[6, 7, 7], [0, 2, 2]], // 2 players are tied for 1st place

    ])("Correct bonus score is calculated for 3 players game score=%j expected=%j", (scores: number[], expectedBonuses: number[]) => {
        const bonusScores = calcBonusScores(scores);

        expect(bonusScores).toEqual(expectedBonuses);
    });

    test.each([
        [[0, 0, 0, 0], [0, 0, 0, 0]], // No one has any scores in the tiles
        [[4, 2, 3, 1], [3, 0, 1, 0]], // All players have a unique score
        [[0, 0, 10, 0], [0, 0, 3, 0]], // 1 player with score but others have no score
        [[5, 3, 0, 0], [3, 1, 0, 0]], // 1st place and 2nd place have score but 3rd and 4th place has no score
        [[9, 3, 11, 0], [1, 0, 3, 0]], // 1st place and 2nd and 3th place have score but 4th place has no score
        [[7, 7, 7, 7], [1, 1, 1, 1]], // all players are tied for 1st place
        [[7, 4, 3, 4], [3, 0, 0, 0]], // 1st place but 2nd place is tied
        [[6, 7, 7,  5], [0, 2, 2, 0]], // 2 players are tied for 1st place
        [[6, 6, 1,  6], [1, 1, 0, 1]], // 3 players are tied for 1st place


    ])("Correct bonus score is calculated for 4 players game score=%j expected=%j", (scores: number[], expectedBonuses: number[]) => {
        const bonusScores = calcBonusScores(scores);

        expect(bonusScores).toEqual(expectedBonuses);
    });

    // The expansion for 5 and 6 players does not change the rule for 3 and 4.
    test.each([
        [[1, 5, 3, 4, 2], [0, 3, 0, 1, 0]],
        [[5, 5, 3, 2, 1], [2, 2, 0, 0, 0]],
        [[5, 5, 5, 4, 1], [1, 1, 1, 0, 0]],
        [[1, 2, 3, 4, 5, 6], [0, 0, 0, 0, 1, 3]],
        [[6, 4, 4, 3, 2, 1], [3, 0, 0, 0, 0, 0]],
        [[0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0]],
    ])("Correct bonus score is calculated for 5 and 6 players game score=%j expected=%j", (scores: number[], expectedBonuses: number[]) => {
        const bonusScores = calcBonusScores(scores);

        expect(bonusScores).toEqual(expectedBonuses);
    });

});

test("calcPlayerDisplayScores adds the majority bonus to the habitat score and the total", () => {
    // arrange
    const players = [
        {...scoreDetections(makeDetections({habitats: {forest: [[0, 0], [1, 0]]}, tokens: {bear: [[0, 0], [1, 0]]}})), natureTokenPoints: 3},
        scoreDetections(makeDetections({habitats: {forest: [[0, 0]]}})),
    ];
    const cards = {bear: ScoreCard.A, fox: ScoreCard.A, hawk: ScoreCard.A, salmon: ScoreCard.A, wapiti: ScoreCard.A} as const;

    // act
    const [winner, other] = calcPlayerDisplayScores(players, cards, 2);

    // assert
    expect(winner).toMatchObject({forest: {score: 2, bonusScore: 2}, totalAnimalScore: 4, totalHabitatScore: 4, totalScore: 11});
    expect(other).toMatchObject({forest: {score: 1, bonusScore: 0}, totalHabitatScore: 1, totalScore: 1});
});
