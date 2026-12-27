import * as React from 'react';
import useImageCanvasContext from "../hooks/useImageCanvasContext";
import {Line} from 'react-konva';


interface IProps {
    bbox : [number, number, number, number];
    stroke?: string;
    fill?: string;
    strokeWidth?: number;
}

export default function CanvasBBox({bbox, fill, stroke, strokeWidth}: IProps): React.JSX.Element {
    const {imageDimensions} = useImageCanvasContext();
    const {imageWidth, imageHeight, xOffset, yOffset} = imageDimensions;
    const [x1n, y1n, x2n, y2n] = bbox;

    const pointsFlattened = [[x1n, y1n], [x2n, y1n], [x2n, y2n], [x1n, y2n]]
        .map(([x, y]) => [x * imageWidth + xOffset, y * imageHeight + yOffset])
        .flat();

    return (
        <Line
            points={pointsFlattened}
            closed
            stroke={stroke}
            fill={fill}
            strokeWidth={strokeWidth}
        />
    );
}
