import * as React from 'react';
import useImageCanvasContext from "../hooks/useImageCanvasContext";
import {Line} from 'react-konva';
import {Polygon} from "../../../../types/perception";



interface IProps {
    polygon : Polygon;
    stroke?: string;
    fill?: string;
    strokeWidth?: number;
}

export default function CanvasMask({polygon, fill, stroke, strokeWidth}: IProps): React.JSX.Element {
    const {imageDimensions} = useImageCanvasContext();
    const {imageWidth, imageHeight, xOffset, yOffset} = imageDimensions;
    const pointsFlattened = polygon.map(([x, y]) => [x * imageWidth + xOffset, y * imageHeight + yOffset]).flat();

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
