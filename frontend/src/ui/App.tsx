import * as React from 'react';
import {Box, IconButton, Link, Menu, MenuItem, Toolbar, Typography,} from '@mui/material';
import AppBar from '@mui/material/AppBar';
import Grid from '@mui/material/Grid';

import MenuIcon from '@mui/icons-material/Menu';
import Button from "@mui/material/Button";
import PersistentDismissibleAlert from "./common/components/PersistentDismissibleAlert";
import NPlayerSelectionButtonGroup from "./features/scoringDisplay/components/NPlayerSelectionButtonGroup";
import ScoringTable from "./features/scoringDisplay/components/ScoringTable";
import ResultInspectionModal from "./features/resultInspection/components/ResultInspectionModal";
import ImageUploadModal from "./features/imageUpload/components/ImageUploadModal";
import * as constants from "../constants";

interface IMenuItem {
    href: string;
    text: string;
}

export default function App() {
    const [anchorElNav, setAnchorElNav] = React.useState<null | HTMLElement>(null);

    const handleOpenNavMenu = (event: React.MouseEvent<HTMLElement>) => {
        setAnchorElNav(event.currentTarget);
    };


    const handleCloseNavMenu = () => {
        setAnchorElNav(null);
    };


    const menuItems = [
        {href: "https://youtu.be/-_Wsx1XvJgQ", text: "How to use"},
        {href: "https://github.com/j0rd1smit/cascadia-score-calculator-issues/issues", text: "Report bug"},
        {href: "https://github.com/j0rd1smit/cascadia-calculator", text: "Source code"},
        {href: "https://jordismit.com/about/", text: "About"},
    ]

    return (
        <div>
            <PersistentDismissibleAlert
                storageKey="hasDismissedAlert"
                severity="info"
                color="info"
                sx={{position: "fixed", width: "100%", bottom: 0, zIndex: 3}}
            >
                This application is still in active development. Feel free to use try it out already. Please let me know if you encounter any issues.
            </PersistentDismissibleAlert>

            <Box sx={{display: 'flex', paddingTop: "68px", paddingLeft: 2, paddingRight: 2, paddingBottom: 2}}>
                <AppBar component="nav">
                    <Toolbar>
                        <Typography
                            variant="h6"
                            component="div"
                            sx={{flexGrow: 1, display: {sm: 'block'}}}
                        >
                            Cascadia Score Calculator
                        </Typography>
                        <Box sx={{flexGrow: 0, display: {xs: 'none', md: 'flex'}}}>
                            {menuItems.map((item: IMenuItem) => (
                                <Button
                                    component={Link}
                                    key={item.text}
                                    onClick={handleCloseNavMenu}
                                    sx={{my: 2, color: 'white'}}
                                    href={item.href}
                                    target={"_blank"}
                                >
                                    {item.text}
                                </Button>
                            ))}
                        </Box>
                        <Box sx={{flexGrow: 0, display: {xs: 'flex', md: 'none'}}}>
                            <IconButton
                                size="large"
                                aria-label="account of current user"
                                aria-controls="menu-appbar"
                                aria-haspopup="true"
                                onClick={handleOpenNavMenu}
                                color="inherit"
                            >
                                <MenuIcon/>
                            </IconButton>
                            <Menu
                                id="menu-appbar"
                                anchorEl={anchorElNav}
                                anchorOrigin={{
                                    vertical: 'bottom',
                                    horizontal: 'left',
                                }}
                                keepMounted
                                transformOrigin={{
                                    vertical: 'top',
                                    horizontal: 'left',
                                }}
                                open={Boolean(anchorElNav)}
                                onClose={handleCloseNavMenu}
                                sx={{display: {xs: 'block', md: 'none'}}}
                            >
                                {menuItems.map((item: IMenuItem) => (
                                    <MenuItem onClick={handleCloseNavMenu} key={item.text}>
                                        <Typography
                                            sx={{textAlign: 'center'}}
                                            component={Link}
                                            href={item.href}
                                            target={"_blank"}
                                            underline={"none"}
                                            color={"inherit"}
                                        >
                                            {item.text}
                                        </Typography>

                                    </MenuItem>
                                ))}

                            </Menu>
                        </Box>
                    </Toolbar>
                </AppBar>


                <Grid container spacing={2} justifyContent={"center"}>
                    <Grid item xs={12} container justifyContent="center">
                        <Typography variant="h6">Number of players</Typography>
                    </Grid>
                    <Grid item xs={12} container justifyContent="center">
                        <NPlayerSelectionButtonGroup minNPlayers={constants.MIN_N_PLAYERS} maxNPlayers={constants.MAX_N_PLAYERS}/>
                    </Grid>
                    <Grid item xs={12} container justifyContent="center" sx={{paddingBottom: 3}}>
                        <ScoringTable/>
                    </Grid>
                </Grid>
            </Box>

            <ImageUploadModal/>
            <ResultInspectionModal/>

        </div>
    );
}
