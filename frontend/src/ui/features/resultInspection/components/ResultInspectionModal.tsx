import * as React from 'react';
import AppBar from "@mui/material/AppBar";
import {
    ClickAwayListener,
    Dialog,
    Grow,
    IconButton, MenuItem,
    MenuList,
    Paper,
    Popper,
    Tab,
    Tabs,
    Toolbar
} from "@mui/material";
import Typography from "@mui/material/Typography";
import ForestIcon from '@mui/icons-material/Forest';
import FullScreenModalTransition from "../../../common/components/FullScreenModalTransition";
import PetsIcon from '@mui/icons-material/Pets';
import ImageCanvas from "../../imageCanvas/components/ImageCanvas";
import useApplicationState from "../../../common/hooks/useGlobalState";
import useImageFileSrc from "../../../common/hooks/useImageFileSrc";
import CanvasMask from "../../imageCanvas/components/CanvasMask";
import ArrowBackIcon from '@mui/icons-material/ArrowBack';
import MoreVertIcon from '@mui/icons-material/MoreVert';
import {labelColorMapping} from "../../imageCanvas/utils/labelColorMapping";


export default function ResultInspectionModal(): React.JSX.Element {
    const {
        resultInspectionModal,
        playerImages,
        closeResultInspectionModal,
        setPlayerImage,
        openImageUploadModal,
        setPlayerPrediction,
        playerPredictions,
    } = useApplicationState();
    const {isOpen, playerIndex} = resultInspectionModal
    const [activeTab, setActiveTab] = React.useState(0);
    const playerImage = playerImages[playerIndex];
    const {imageSrc} = useImageFileSrc(playerImage);

    const [isMenuOpen, setIsMenuOpen] = React.useState(false);
    const menuAnchorRef = React.useRef<HTMLButtonElement>(null);

    const playPrediction = playerPredictions[playerIndex];
    const habitatMasks = playPrediction === undefined ? [] : playPrediction.habitatMasks;
    const animalMasks = playPrediction === undefined ? [] : playPrediction.animalMasks;


    // Reset state when the modal is closed
    React.useEffect(() => {
        if (!isOpen) {
            setActiveTab(0);
            setIsMenuOpen(false);
        }
    }, [isOpen]);

    const handleMenuClose = (event: Event | React.SyntheticEvent) => {
        if (
            menuAnchorRef.current &&
            menuAnchorRef.current.contains(event.target as HTMLElement)
        ) {
            return;
        }

        setIsMenuOpen(false);
    };

    const onClickRemoveImageBtn = () => {
        setPlayerImage(undefined, resultInspectionModal.playerIndex);
        setPlayerPrediction(undefined, resultInspectionModal.playerIndex);
        closeResultInspectionModal();
    }

    const onClickReplaceImageBtn = () => {
        closeResultInspectionModal();
        openImageUploadModal(resultInspectionModal.playerIndex);
    }

    return (
        <Dialog
            fullScreen
            open={resultInspectionModal.isOpen}
            onClose={closeResultInspectionModal}
            TransitionComponent={FullScreenModalTransition}
        >
            <AppBar sx={{position: 'relative'}}>
                <Toolbar>
                    <IconButton
                        edge="end"
                        color="inherit"
                        onClick={closeResultInspectionModal}
                        aria-label="go-back"
                    >
                        <ArrowBackIcon/>
                    </IconButton>
                    <Typography sx={{ml: 2, flex: 1, textAlign: "center"}} variant="h6" component="div">
                        Results Player {resultInspectionModal.playerIndex + 1}
                    </Typography>
                    <IconButton
                        edge="end"
                        color="inherit"
                        onClick={() => setIsMenuOpen(true)}
                        aria-label="options"
                        ref={menuAnchorRef}
                    >
                        <MoreVertIcon/>
                    </IconButton>
                    <Popper
                        open={isMenuOpen}
                        anchorEl={menuAnchorRef.current}
                        role={undefined}
                        placement="bottom-start"
                        transition
                        disablePortal
                    >
                        {({TransitionProps, placement}) => (
                            <Grow
                                {...TransitionProps}
                                style={{
                                    transformOrigin:
                                        placement === 'bottom-start' ? 'left top' : 'left bottom',
                                }}
                            >
                                <Paper>
                                    <ClickAwayListener onClickAway={handleMenuClose}>
                                        <MenuList>
                                            <MenuItem onClick={onClickReplaceImageBtn}>Replace image</MenuItem>
                                            <MenuItem onClick={onClickRemoveImageBtn}>Remove image</MenuItem>
                                        </MenuList>
                                    </ClickAwayListener>
                                </Paper>
                            </Grow>
                        )}
                    </Popper>
                </Toolbar>
            </AppBar>
            {imageSrc && (
                <ImageCanvas src={imageSrc}>
                    {(activeTab === 0 && (animalMasks.map((maskPrediction, index) => (
                        <CanvasMask
                            key={`result-inspection-animal-mask-${index}`}
                            polygon={maskPrediction.polygon}
                            fill={labelColorMapping(maskPrediction.label)}
                            strokeWidth={1}
                            stroke={"black"}
                        />))))}
                    {(activeTab === 1 && (habitatMasks.map((maskPrediction, index) => (
                        <CanvasMask
                            key={`result-inspection-habitat-mask-${index}`}
                            polygon={maskPrediction.polygon}
                            fill={labelColorMapping(maskPrediction.label)}
                            strokeWidth={1}
                            stroke={"black"}
                        />))))}
                </ImageCanvas>
            )}
            <Paper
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
                <Tabs
                    value={activeTab}
                    aria-label="icon label tabs example"
                    centered
                >
                    <Tab
                        icon={<PetsIcon/>}
                        label="ANIMALS"
                        onClick={() => setActiveTab(0)}
                    />
                    <Tab
                        icon={<ForestIcon/>}
                        label="HABITATS"
                        onClick={() => setActiveTab(1)}
                    />
                </Tabs>
            </Paper>
        </Dialog>
    );
}
