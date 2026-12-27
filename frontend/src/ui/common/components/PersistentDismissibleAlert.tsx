import * as React from 'react';
import {Alert, Theme} from "@mui/material";
import {SxProps} from "@mui/system";

interface IProps {
    storageKey: string;
    children: React.ReactNode;
    sx?: SxProps<Theme>
    severity?: "error" | "info" | "success" | "warning";
    color?: "error" | "info" | "success" | "warning";

}

export default function PersistentDismissibleAlert(props: IProps): React.JSX.Element {
    const [hasDismissedAlert, setHasDismissedAlert] = React.useState(() => localStorage.getItem(props.storageKey) === "true");

    const dismiss = () => {
        localStorage.setItem(props.storageKey, "true");
        setHasDismissedAlert(true);
    };

    if (hasDismissedAlert) {
        return (<React.Fragment/>);
    }

    return (
        <Alert
            severity={props.severity ?? "info"}
            color={props.color ?? "info"}
            sx={props.sx}
            onClose={dismiss}
        >
            {props.children}
        </Alert>
    );
}
