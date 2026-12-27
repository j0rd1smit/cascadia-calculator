import * as React from 'react';
import { Badge, Box, IconButton, Input } from "@mui/material";
import RemoveIcon from "@mui/icons-material/Remove";
import AddIcon from "@mui/icons-material/Add";
import TableCell from "@mui/material/TableCell";
import { useMediaQuery, useTheme } from "@mui/material";

interface IProps {
    score: number;
    bonusScore?: number;
    setScore: (score: number) => void;
}

const ARIA_LABEL_DECREASE = "decrease";
const ARIA_LABEL_INCREASE = "increase";
const COLOR = "primary";

export default function EditableTableCell(props: IProps): React.JSX.Element {
    const { score, bonusScore, setScore} = props;
    const theme = useTheme();
    const isXs = useMediaQuery(theme.breakpoints.only("xs"));

    const onIncrement = () => setScore(score + 1);
    const onDecrement = () => setScore(score - 1);
    const onInputChanged = (event: React.ChangeEvent<HTMLInputElement>) => {
        const value = event.target.value.replace(/\s/g, "");
        if (value === "") {
            setScore(0);
            return;
        }
        const intValue = parseInt(value);
        if (isNaN(intValue)) {
            return;
        }
        setScore(intValue);
    }

    return (
        <TableCell align="center" sx={{ padding: 0, overflow: "hidden" }}>
            <Box
                width={{ xs: 100, sm: 150 }}
                display="flex"
                justifyContent="center"
                alignItems="center"
                margin="auto"
                paddingY={1}
            >
                {!isXs && (
                    <IconButton aria-label={ARIA_LABEL_DECREASE} size="small" onClick={onDecrement}>
                        <RemoveIcon />
                    </IconButton>
                )}
                <Badge badgeContent={bonusScore} color={COLOR} invisible={bonusScore === undefined}>
                    <Input
                        value={score}
                        disableUnderline={!isXs}
                        inputProps={{ style: { textAlign: "center" } }}
                        sx={{ width: 50 }}
                        onChange={onInputChanged}
                    />
                </Badge>
                {!isXs && (
                    <IconButton aria-label={ARIA_LABEL_INCREASE} size="small" onClick={onIncrement}>
                        <AddIcon />
                    </IconButton>
                )}
            </Box>
        </TableCell>
    );
}