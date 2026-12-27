import * as React from 'react';
import {Box, Paper, Stack} from "@mui/material";
import Typography from "@mui/material/Typography";
import Button from "@mui/material/Button";

interface IProps {
    onClickCancel: () => void;
    onClickAccept: () => void;
}

export default function CancelOrAcceptDialog(props: IProps): React.JSX.Element {
    const {onClickCancel, onClickAccept} = props;
    return (
        <Paper
            role="dialog"
            aria-modal="false"
            square
            variant="outlined"
            tabIndex={-1}
            sx={{
                m: 0,
                p: 2,
                borderWidth: 0,
                borderTopWidth: 1,

            }}
        >
            <Stack
                direction={{xs: 'column', sm: 'row'}}
                justifyContent="space-between"
                gap={2}
            >
                <Box
                    sx={{
                        flexShrink: 1,
                        alignSelf: {xs: 'flex-start', sm: 'center'},
                        width: '100%' // Added width for the container
                    }}
                >
                    <Typography>Are you sure you want to upload this one?</Typography>
                </Box>
                <Stack
                    gap={2}
                    direction="row"
                    sx={{
                        flexShrink: 0,
                        alignSelf: {xs: 'flex-end', sm: 'center'},
                    }}
                >
                    <Button
                        size="small"
                        onClick={onClickCancel}
                    >
                        Cancel
                    </Button>
                    <Button
                        size="small"
                        variant="contained"

                        onClick={onClickAccept}
                    >
                        Accept
                    </Button>
                </Stack>
            </Stack>
        </Paper>
    );
}
