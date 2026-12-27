import * as React from 'react';
import {useEffect, useState, useRef, useContext, createContext} from 'react';
import useImage from 'use-image';
import {CanvasContainerDimensions, ImageDimensions} from "../../resultInspection/types";

// Define context interfaces
interface ContextProps {
    dimensions: CanvasContainerDimensions;
    containerRef: React.RefObject<HTMLDivElement>;
    src: string;
    image: HTMLImageElement | undefined;
    imageDimensions: ImageDimensions;
}

// Define context and default values
const UseImageCanvasContext = createContext<ContextProps | undefined>(undefined);

// Custom hook to handle container resizing
const useContainerDimensions = (containerRef: React.RefObject<HTMLDivElement>): CanvasContainerDimensions => {
    const [dimensions, setDimensions] = useState<CanvasContainerDimensions>({width: 0, height: 0});

    useEffect(() => {
        const updateDimensions = () => {
            if (containerRef.current) {
                setDimensions({
                    width: containerRef.current.offsetWidth,
                    height: containerRef.current.offsetHeight,
                });
            }
        };

        updateDimensions();
        window.addEventListener('resize', updateDimensions);
        window.addEventListener('load', updateDimensions);

        return () => {
            window.removeEventListener('resize', updateDimensions);
            window.removeEventListener('load', updateDimensions);
        };
    }, [containerRef]);

    return dimensions;
};

// Custom hook to handle image dimensions
const useImageDimensions = (src: string, containerDimensions: CanvasContainerDimensions): [HTMLImageElement | undefined, ImageDimensions] => {
    const [image] = useImage(src);
    const [imageDimensions, setImageDimensions] = useState<ImageDimensions>({
        imageWidth: 0,
        imageHeight: 0,
        xOffset: 0,
        yOffset: 0
    });

    useEffect(() => {
        if (!image) {
            return;
        }

        let imageWidth = containerDimensions.width;
        let imageHeight = (image.height / image.width) * imageWidth;

        if (imageHeight > containerDimensions.height) {
            imageHeight = containerDimensions.height;
            imageWidth = (image.width / image.height) * imageHeight;
        }

        const yOffset = (containerDimensions.height - imageHeight) / 2;
        const xOffset = (containerDimensions.width - imageWidth) / 2;

        setImageDimensions({imageWidth, imageHeight, xOffset, yOffset});
    }, [image, containerDimensions]);

    return [image, imageDimensions];
};

// Combined hook
const useImageCanvas = (src: string): ContextProps => {
    const containerRef = useRef<HTMLDivElement | null>(null);
    const dimensions = useContainerDimensions(containerRef);
    const [image, imageDimensions] = useImageDimensions(src, dimensions);

    return {dimensions, containerRef, src, image, imageDimensions};
};

export const ImageCanvasContextProvider: React.FC<{ src: string, children: React.ReactNode }> = ({src, children}) => {
    const contextValue = useImageCanvas(src);

    return (
        <UseImageCanvasContext.Provider value={contextValue}>
            {children}
        </UseImageCanvasContext.Provider>
    );
};

export default function useImageCanvasContext(): ContextProps {
    const context = useContext(UseImageCanvasContext);
    if (!context) {
        throw new Error(`useImageCanvasContext must be used within a ImageCanvasContextProvider`);
    }
    return context;
};
