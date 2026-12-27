import * as React from 'react';
import {Box, LinearProgress} from "@mui/material";
import Typography from "@mui/material/Typography";

interface IProps {
  value: number;
}

export default function LinearProgressWithLabel(props: IProps): React.JSX.Element {
    return (
        <Box sx={{ display: 'flex', alignItems: 'center' }}>
          <Box sx={{ width: '100%', mr: 1 }}>
            <LinearProgress variant="determinate" {...props} />
          </Box>
          <Box sx={{ minWidth: 35 }}>
            <Typography variant="body2" color="text.secondary">{`${Math.round(
                props.value,
            )}%`}</Typography>
          </Box>
        </Box>
    );
}
