import * as React from 'react';
import useImageFileSrc from "../../../common/hooks/useImageFileSrc";
import {Avatar, Box, IconButton, Tooltip} from "@mui/material";
import CameraAltIcon from "@mui/icons-material/CameraAlt";
import EditIcon from '@mui/icons-material/Edit';
import useApplicationState from "../../../common/hooks/useGlobalState";


interface IProps {
    imageFile: File;
    playerIndex: number;
}

export default function ImageFilePrevAvatar({imageFile, playerIndex}: IProps): React.JSX.Element {
    const {openResultInspectionModal} = useApplicationState();
    const [hover, setHover] = React.useState(false);
    const {imageSrc} = useImageFileSrc(imageFile);

    if (imageSrc === null) {
        return (
            <Avatar
                sx={{margin: "auto"}}
            >
                <CameraAltIcon/>
            </Avatar>
        );
    }


    return (
        <Box
            position="relative"
            display="inline-block"
            onMouseEnter={() => setHover(true)}
            onMouseLeave={() => setHover(false)}
            onClick={() => openResultInspectionModal(playerIndex)}
        >
            <Avatar
                alt="User Avatar"
                sx={{margin: "auto"}}
                src={imageSrc}
            />
            {hover && (
                <Tooltip title="Edit">
                    <IconButton
                        sx={{
                            position: 'absolute',
                            top: 0,
                            right: 0,
                            bgcolor: 'rgba(0, 0, 0, 0.3)',
                            color: 'white',
                            '&:hover': {
                                bgcolor: 'rgba(0, 0, 0, 0.3)',
                            },
                        }}
                        onClick={() => openResultInspectionModal(playerIndex)}
                    >
                        <EditIcon/>
                    </IconButton>
                </Tooltip>
            )}
        </Box>
    );
};

