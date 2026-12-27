import * as React from 'react';
import AppBar from "@mui/material/AppBar";
import {
    Backdrop,
    Box,
    CircularProgress,
    Dialog, DialogActions, DialogContent, DialogContentText, DialogTitle,
    IconButton,
    Toolbar
} from "@mui/material";
import Typography from "@mui/material/Typography";
import Button from "@mui/material/Button";
import FullScreenModalTransition from "../../../common/components/FullScreenModalTransition";
import {styled} from '@mui/system';
import useDropzone from "../hooks/useDropzone";
import CancelOrAcceptDialog from "./CancelOrAcceptDialog";
import LinearProgressWithLabelDialog from "./LinearProgressWithLabelDialog";
import useApplicationState from "../../../common/hooks/useGlobalState";
import ArrowBackIcon from "@mui/icons-material/ArrowBack";
import ImageCanvas from "../../imageCanvas/components/ImageCanvas";
import useImageFileSrc from "../../../common/hooks/useImageFileSrc";
import CanvasMask from "../../imageCanvas/components/CanvasMask";
import {labelColorMapping} from "../../imageCanvas/utils/labelColorMapping";
import useImageProcessWorker from "../hooks/useImageProcessWorker";
import {GameScore} from "../../../../types/scores";
import {PlayerPrediction} from "../../../../types/resultInspection";



const DropZoneBox = styled(Box)(({theme}) => ({
    border: '2px dashed #d3d3d3',
    padding: theme.spacing(5),
    textAlign: 'center',
    cursor: 'pointer',
    margin: 'auto',
    width: '100%',
    maxWidth: '600px',
    height: '200px',
    display: 'flex',
    flexDirection: 'column', // Add this line
    justifyContent: 'center',
    alignItems: 'center'
}));


export default function ImageUploadModal(): React.JSX.Element {
    const {getDropZoneRootProps, getDropZoneInputProps} = useDropzone();
    const {
        imageUploadModal,
        closeImageUploadModal,
        setImageUploadModalFile,
        setPlayerGameScore,
        setPlayerImage,
        setPlayerPrediction,
        playerGameScores,
    } = useApplicationState();
    const imageFile = imageUploadModal.file;
    const {imageSrc} = useImageFileSrc(imageFile);
    const {playerIndex, isOpen} = imageUploadModal;


    const onUploadComplete = (gameScore: GameScore, playerPrediction: PlayerPrediction) => {
        setPlayerImage(imageFile, playerIndex);
        setPlayerPrediction(playerPrediction, playerIndex);
        // A photo does not show these, the player types them in.
        const {natureTokenPoints, landmarkPoints} = playerGameScores[playerIndex];
        setPlayerGameScore({...gameScore, natureTokenPoints, landmarkPoints}, playerIndex);
        closeImageUploadModal();
    }

    const {
        intermediateMaskPredictions,
        uploadImage,
        errorMessage,
        isInProgress,
        progress,
        cancelUpload,
    } = useImageProcessWorker(onUploadComplete);

    const onClose = () => {
        cancelUpload();
        closeImageUploadModal();
    }

    const inProgressContent = () => {
        if (!isInProgress) {
            return (<React.Fragment/>);
        }

        if (errorMessage !== undefined) {
            const onClearImage = () => {
                cancelUpload();
                setImageUploadModalFile(undefined);
            }

            return (
                <Dialog
                    open={true}
                    onClose={onClearImage}
                >
                    <DialogTitle>
                        Oops! Something went wrong
                    </DialogTitle>
                    <DialogContent>
                        <DialogContentText>
                            {errorMessage}
                        </DialogContentText>
                    </DialogContent>
                    <DialogActions>
                        <Button autoFocus onClick={onClearImage}>
                            Clear image
                        </Button>
                    </DialogActions>
                </Dialog>
            );
        }

        return (
            <Backdrop
                sx={{color: '#fff', zIndex: (theme) => theme.zIndex.drawer + 1}}
                open={isInProgress}
            >
                <CircularProgress color="inherit"/>
            </Backdrop>
        );
    }

    const mainContent = () => {
        if (imageFile !== undefined && imageSrc !== null) {
            return (
                <ImageCanvas src={imageSrc}>
                    {intermediateMaskPredictions
                        .filter((maskPrediction) => maskPrediction.label !== "Tile")
                        .map((maskPrediction, index) => (
                            <CanvasMask
                                key={`image-upload-modal-polygon-${index}`}
                                polygon={maskPrediction.polygon}
                                fill={labelColorMapping(maskPrediction.label)}
                                stroke={"black"}
                                strokeWidth={1}
                            />
                        ))}
                </ImageCanvas>
            )
        }
        return (
            <Box
                sx={{
                    flexGrow: 1,
                    display: 'flex',
                    flexDirection: 'column',
                    justifyContent: 'center',
                    alignItems: 'center',
                    overflow: "auto",
                }}
            >
                <DropZoneBox {...getDropZoneRootProps()}>
                    <input {...getDropZoneInputProps()} />
                    <Typography variant="body1">Drag 'n' drop some files here, or click to select files</Typography>
                    <Button size="small" variant="outlined" sx={{mt: 2}}>
                        Open file dialog
                    </Button>
                </DropZoneBox>
            </Box>
        )
    }
    const onClickCancel = () => {
        if (imageFile !== undefined) {
            setImageUploadModalFile(undefined);
        } else {
            closeImageUploadModal();
        }
    }

    const onClickAccept = async () => {
        if (imageFile === undefined) {
            return;
        }
        await uploadImage(imageFile);
    }

    const footerContent = () => {
        if (imageFile !== null && isInProgress) {
            return (
                <LinearProgressWithLabelDialog value={progress || 0}/>
            );
        }

        if (imageFile !== undefined) {
            return (
                <CancelOrAcceptDialog onClickCancel={onClickCancel} onClickAccept={onClickAccept}/>
            );
        }

        return (
            <React.Fragment></React.Fragment>
        )
    }

    return (
        <Dialog
            fullScreen
            open={isOpen}
            onClose={onClose}
            TransitionComponent={FullScreenModalTransition}
        >
            {/* Above the backdrop, so going back works while a photo is processed. */}
            <AppBar sx={{position: 'relative', zIndex: (theme) => theme.zIndex.drawer + 2}}>
                <Toolbar>
                    <IconButton
                        edge="end"
                        color="inherit"
                        onClick={onClose}
                        aria-label="go-back"
                    >
                        <ArrowBackIcon/>
                    </IconButton>
                    <Typography sx={{ml: 2, flex: 1, textAlign: "center"}} variant="h6" component="div">
                        Image Upload For Player {playerIndex + 1}
                    </Typography>
                </Toolbar>
            </AppBar>
            {inProgressContent()}
            {mainContent()}
            {footerContent()}
        </Dialog>
    );
}
