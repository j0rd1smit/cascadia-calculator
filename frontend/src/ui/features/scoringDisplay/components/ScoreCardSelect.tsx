import * as React from 'react';
import { FormControl, MenuItem, Select, SelectChangeEvent } from "@mui/material";
import useApplicationState from "../../../common/hooks/useGlobalState";
import {AnimalToken, ScoreCard} from "../../../../types/cascadiaDomain";


interface IProps {
    animal: AnimalToken;
    value: ScoreCard;
}

export default function ScoreCardSelect(props: IProps): React.JSX.Element {
    const { animal, value } = props;
    const { setActiveScoreCard } = useApplicationState();

    const isScoreValid = (score: unknown): score is ScoreCard => {
        return Object.values(ScoreCard).includes(score as ScoreCard);
    }

    const onChange = (event: SelectChangeEvent<ScoreCard>) => {
        const selectedValue = event.target.value;
        if (isScoreValid(selectedValue)) {
            setActiveScoreCard(animal, selectedValue);
        } else {
            console.error(`Invalid score selected: ${selectedValue}`);
        }
    }

    return (
        <FormControl sx={{m: 1}}>

            <Select
                labelId={`${animal}-score-select-helper-label`}
                id={`${animal}-select-helper`}
                value={value}
                variant={"outlined"}
                onChange={onChange}
                size={"small"}
            >
                {Object.values(ScoreCard).map((option, index) => (
                    <MenuItem
                        key={`${animal}-option-${index}`}
                        value={option}>
                        {option}
                    </MenuItem>
                ))}
            </Select>
        </FormControl>
    );
}
