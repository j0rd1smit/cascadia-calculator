import {useDropzone} from 'react-dropzone';
import useApplicationState from "../../../common/hooks/useGlobalState";

export default function useImageDropzone() {
    const {setImageUploadModalFile} = useApplicationState();

    const onDrop = (acceptedFiles: File[]) => {
        setImageUploadModalFile(acceptedFiles[0]);
    };


    const {getRootProps, getInputProps} = useDropzone({
        onDrop,
        multiple: false,
        accept: {
            'image/*': ['.jpeg', '.png']
        }
    });

    return {
        getDropZoneRootProps: getRootProps,
        getDropZoneInputProps: getInputProps
    }
}
