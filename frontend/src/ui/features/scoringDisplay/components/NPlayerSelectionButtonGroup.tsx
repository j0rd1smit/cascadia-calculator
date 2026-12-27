import * as React from 'react';
import Button from "@mui/material/Button";
import ButtonGroup from "@mui/material/ButtonGroup";

import {range} from "lodash";
import useApplicationState from "../../../common/hooks/useGlobalState";

interface IProps {
    minNPlayers: number;
    maxNPlayers: number;
}

export default function NPlayerSelectionButtonGroup(props: IProps): React.JSX.Element {
    const {nPlayers, setNPlayers} = useApplicationState();

    const maxNPlayers = Math.max(props.maxNPlayers, nPlayers);
    const minNPlayers = Math.max(props.minNPlayers, 1);
    return (
        <ButtonGroup variant="outlined" aria-label="outlined primary button group">
            {range(minNPlayers, maxNPlayers + 1).map((i) => (
                <Button
                    key={`n_player_selection_button_group_${i}`}
                    disabled={nPlayers === i}
                    onClick={() => setNPlayers(i)}>
                    {i}
                </Button>
            ))}
        </ButtonGroup>
    );
}
