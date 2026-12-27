import {useEffect, useState} from "react";
import {OptionalFile} from "../../../types/miscellaneous";




export default function useImageFileSrc(imageFile: OptionalFile) {
    const [imageSrc, setImageSrc] = useState<string | null>(null);
    const [isPortrait, setIsPortrait] = useState<boolean>(false);

    useEffect(() => {
        if (imageFile) {
            const objectUrl = URL.createObjectURL(imageFile);
            setImageSrc(objectUrl);

            // Determine if the image is portrait or landscape
            const img = new Image();
            img.src = objectUrl;
            img.onload = () => {
                setIsPortrait(img.height > img.width);

            };

            // Clean up the object URL and the onload listener when the component is unmounted or the file changes
            return () => {
                URL.revokeObjectURL(objectUrl);
                setImageSrc(null);
                img.onload = null;
            };
        } else {
            setImageSrc(null);
        }
    }, [imageFile]);

    return {
        imageSrc,
        isPortrait
    }
}