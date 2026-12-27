import * as React from 'react';
import useApplicationState from "../../../common/hooks/useGlobalState";
import CameraAltIcon from "@mui/icons-material/CameraAlt";
import Button from "@mui/material/Button";
import ImageFilePrevAvatar from "./ImageFilePrevAvatar";

interface IProps {
    playerIndex: number;
}

export default function UploadOrInspectView({playerIndex}: IProps): React.JSX.Element {
    const {playerImages, openImageUploadModal} = useApplicationState();
    const playerImage = playerImages[playerIndex];


    if (playerImage === undefined) {
        return (
            <Button
                endIcon={<CameraAltIcon/>}
                aria-label={`upload-image-${playerIndex}`}
                variant={"text"}
                onClick={() => openImageUploadModal(playerIndex)}
            >
                Upload
            </Button>
        );
    }


    return (
        <ImageFilePrevAvatar imageFile={playerImage} playerIndex={playerIndex}/>
    );
}
