import * as React from 'react';
import {Box, LinearProgress, Paper, Stack} from "@mui/material";
import Typography from "@mui/material/Typography";

interface IProps {
    value: number;
}

export default function LinearProgressWithLabelDialog(props: IProps): React.JSX.Element {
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
                    <Box sx={{display: 'flex', alignItems: 'center'}}>
                        <Box sx={{width: '100%', mr: 1}}>
                            <LinearProgress variant="determinate" {...props} />
                        </Box>
                        <Box sx={{minWidth: 35}}>
                            <Typography variant="body2" color="text.secondary">{`${Math.round(
                                props.value,
                            )}%`}</Typography>
                        </Box>
                    </Box>
                </Box>
            </Stack>
        </Paper>
    );
}
