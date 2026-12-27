import * as React from 'react';
import {Input} from "@mui/material";
import TableCell from "@mui/material/TableCell";

interface IProps {
    value: number;
}


export default function FrozenTableCell(props: IProps): React.JSX.Element {
    const {value} = props;

    return (
        <TableCell
            align="center"
        >
            <Input
                value={value}
                readOnly
                disableUnderline
                inputProps={{style: {textAlign: "center"}}}
                sx={{width: 50}}
            />
        </TableCell>
    );
}
