import * as React from 'react';
import {Avatar, Box, Paper, TableHead, TableRow} from "@mui/material";
import Table from "@mui/material/Table";
import TableCell from "@mui/material/TableCell";
import {range, startCase, toLower} from "lodash";
import TableBody from "@mui/material/TableBody";
import TableContainer from "@mui/material/TableContainer";
import * as constants from "../../../../constants";
import EditableTableCell from "./EditableTableCell";
import FrozenTableCell from "./FrozenTableCell";
import useApplicationState from "../../../common/hooks/useGlobalState";
import UploadOrInspectView from "./UploadOrInspectView";
import {
    calcPlayerDisplayScores,
} from "../../../common/utils/score_utils";
import ScoreCardSelect from "./ScoreCardSelect";
import {AnimalToken, HabitatType} from "../../../../types/cascadiaDomain";



export default function ScoringTable(): React.JSX.Element {
    const {
        nPlayers,
        playerGameScores,
        setAnimalScore,
        setHabitatScore,
        setNatureTokenScore,
        setLandmarkScore,
        activeScoreCards
    } = useApplicationState();
    const playerDisplayScores = calcPlayerDisplayScores(playerGameScores, activeScoreCards, nPlayers);

    return (
        <TableContainer component={Paper}  sx={{maxWidth: 150 + 150 + 150 * nPlayers + 100, padding: 0}} elevation={3} square={false}>
            <Table aria-label="cascadia score card table" size="small">
                <TableHead>
                    <TableRow hover>
                        <TableCell variant={"head"} align="center">Score Item</TableCell>
                        <TableCell variant={"head"} align="center">Score Card</TableCell>
                        {range(nPlayers).map((playerIndex: number) => (
                                <TableCell
                                    variant={"head"}
                                    align="center"
                                    key={`cell-player-${playerIndex}`}
                                >
                                    Player {playerIndex + 1}
                                </TableCell>
                            )
                        )}
                    </TableRow>
                </TableHead>
                <TableBody>
                    <TableRow
                        hover
                        sx={{'&:last-child td, &:last-child th': {border: 0}}}
                    >
                        <TableCell align="center"></TableCell>
                        <TableCell align="center"></TableCell>

                        {range(nPlayers).map((playerIndex: number) => (
                                <TableCell
                                    align="center"
                                    key={`cell-upload-${playerIndex}`}
                                >
                                    <UploadOrInspectView
                                        playerIndex={playerIndex}
                                    />
                                </TableCell>
                            )
                        )}


                    </TableRow>

                    {Object.values(AnimalToken).map((token: string, index) => (
                        <TableRow
                            hover
                            sx={{'&:last-child td, &:last-child th': {border: 0}}}
                            key={`row-animal-${index}`}
                        >
                            <TableCell align="center">
                                <Box display="flex" justifyContent="center" alignItems="center">
                                    <Avatar variant="rounded" src={constants.ANIMAL_TOKEN_URLS[token as AnimalToken]}/>
                                </Box>
                            </TableCell>
                            <TableCell align="center">
                                <Box display="flex" justifyContent="center" alignItems="center">
                                    <ScoreCardSelect
                                        animal={token as AnimalToken}
                                        value={activeScoreCards[token as AnimalToken]}
                                    />
                                </Box>
                            </TableCell>

                            {range(nPlayers).map((playerIndex: number) => (
                                <EditableTableCell
                                    key={`cell-animal-${index}-${playerIndex}`}
                                    score={playerDisplayScores[playerIndex][token as AnimalToken]}
                                    setScore={(score: number) => setAnimalScore(playerIndex, activeScoreCards[token as AnimalToken], token as AnimalToken, score)}
                                />
                            ))}
                        </TableRow>
                    ))}

                    <TableRow
                        hover
                        sx={{'&:last-child td, &:last-child th': {border: 0}}}>
                        <TableCell align="center">Animal Score</TableCell>
                        <TableCell align="center"/>

                        {range(nPlayers).map((playerIndex: number) => (
                                <FrozenTableCell
                                    key={`cell-animal-score-${playerIndex}`}
                                    value={playerDisplayScores[playerIndex].totalAnimalScore}
                                />
                            )
                        )}

                    </TableRow>

                    {Object.values(HabitatType).map((habitat: string, index) => (
                        <TableRow
                            hover
                            sx={{'&:last-child td, &:last-child th': {border: 0}}}
                            key={`row-habitat-${index}`}
                        >
                            <TableCell align="center">
                                {startCase(toLower(habitat))}
                            </TableCell>
                            <TableCell align="center"/>

                            {range(nPlayers).map((playerIndex: number) => (
                                <EditableTableCell
                                    key={`cell-animal-${index}-${playerIndex}`}
                                    score={playerDisplayScores[playerIndex][habitat as HabitatType].score}
                                    bonusScore={playerDisplayScores[playerIndex][habitat as HabitatType].bonusScore}
                                    setScore={(score: number) => setHabitatScore(playerIndex, habitat as HabitatType, score)}
                                />
                            ))}
                        </TableRow>
                    ))}

                    <TableRow
                        hover
                        sx={{'&:last-child td, &:last-child th': {border: 0}}}>
                        <TableCell align="center">Habitat Score</TableCell>
                        <TableCell align="center"/>

                        {range(nPlayers).map((playerIndex: number) => (
                                <FrozenTableCell
                                    key={`cell-habitat-score-${playerIndex}`}
                                    value={playerDisplayScores[playerIndex].totalHabitatScore}
                                />
                            )
                        )}

                    </TableRow>

                    <TableRow
                        hover
                        sx={{'&:last-child td, &:last-child th': {border: 0}}}>
                        <TableCell align="center">Nature Tokens</TableCell>
                        <TableCell align="center"/>

                        {range(nPlayers).map((playerIndex: number) => (
                                <EditableTableCell
                                    key={`cell-nature-tokens-${playerIndex}`}
                                    score={playerDisplayScores[playerIndex].natureTokenScore}
                                    setScore={(score: number) => setNatureTokenScore(playerIndex, score)}
                                />
                            )
                        )}

                    </TableRow>

                    <TableRow
                        hover
                        sx={{'&:last-child td, &:last-child th': {border: 0}}}>
                        <TableCell align="center">Landmarks</TableCell>
                        <TableCell align="center"/>

                        {range(nPlayers).map((playerIndex: number) => (
                                <EditableTableCell
                                    key={`cell-landmarks-score-${playerIndex}`}
                                    score={playerDisplayScores[playerIndex].landmarkScore}
                                    setScore={(score: number) => setLandmarkScore(playerIndex, score)}
                                />
                            )
                        )}

                    </TableRow>

                    <TableRow
                        hover
                        sx={{'&:last-child td, &:last-child th': {border: 0}}}>
                        <TableCell align="center">Total Score</TableCell>
                        <TableCell align="center"/>

                        {range(nPlayers).map((playerIndex: number) => (
                                <FrozenTableCell
                                    key={`cell-total-score-${playerIndex}`}
                                    value={playerDisplayScores[playerIndex].totalScore}
                                />
                            )
                        )}
                    </TableRow>
                </TableBody>
            </Table>
        </TableContainer>
    );
}
