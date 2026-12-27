import React, { createContext, useReducer, useContext, ReactNode, Dispatch } from 'react';
import { ApplicationState } from '../../../types/globalState';
import { globalStateReducer } from './globalStateReducer';
import { ApplicationActions } from './actions';
import {INIT_STATE} from "./initState";

interface GlobalStateContextType {
    state: ApplicationState;
    dispatch: Dispatch<ApplicationActions>;
}

const GlobalStateContext = createContext<GlobalStateContextType | undefined>(undefined);

const GlobalStateProvider: React.FC<{ children: ReactNode }> = ({ children }) => {
    const [state, dispatch] = useReducer(globalStateReducer, INIT_STATE);

    return (
        <GlobalStateContext.Provider value={{ state, dispatch }}>
            {children}
        </GlobalStateContext.Provider>
    );
};

const useGlobalState = (): GlobalStateContextType => {
    const context = useContext(GlobalStateContext);
    if (!context) {
        throw new Error('useGlobalState must be used within a GlobalStateProvider');
    }
    return context;
};

export { GlobalStateProvider, useGlobalState };