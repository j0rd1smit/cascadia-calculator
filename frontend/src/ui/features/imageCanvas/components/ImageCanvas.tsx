import * as React from 'react';
import {Image, Layer, Stage} from "react-konva";
import {Box} from "@mui/material";
import useImageCanvasContext, {ImageCanvasContextProvider} from "../hooks/useImageCanvasContext";


interface IProps {
    children?: React.ReactNode;
    src: string;
}

export default function ImageCanvas({src, children}: IProps): React.JSX.Element {
    return (
        <ImageCanvasContextProvider src={src}>
            <CanvasContent>
                {children}
            </CanvasContent>
        </ImageCanvasContextProvider>
    );
}

interface IPropsCanvasContent {
    children?: React.ReactNode;
}

const CanvasContent = ({children}: IPropsCanvasContent): React.JSX.Element => {
    const {containerRef, dimensions, image, imageDimensions} = useImageCanvasContext();

    return (
        <Box
            ref={containerRef}
            sx={{
                flexGrow: 1,
                display: 'flex',
                flexDirection: 'column',
                justifyContent: 'center',
                alignItems: 'center',
                overflow: 'auto',
                backgroundColor: 'black',
            }}
        >
            <Stage width={dimensions.width} height={dimensions.height}>
                <Layer>
                    <Image
                        image={image}
                        x={imageDimensions.xOffset}
                        y={imageDimensions.yOffset}
                        width={imageDimensions.imageWidth}
                        height={imageDimensions.imageHeight}
                    />
                </Layer>
                {children && (
                    <Layer>
                        {children}
                    </Layer>
                )}
            </Stage>
        </Box>
    );
};
