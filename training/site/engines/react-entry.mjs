// React 19 브라우저 실습 런타임 진입점. copy-engines.mjs가 public/engines/react-runtime.js(IIFE)로 번들해요.
import * as React from "react";
import { createRoot } from "react-dom/client";

const g = globalThis;
g.React = React;
g.ReactDOM = { createRoot };
g.createRoot = createRoot;
g.Fragment = React.Fragment;
g.useState = React.useState;
g.useEffect = React.useEffect;
g.useRef = React.useRef;
g.useMemo = React.useMemo;
g.useCallback = React.useCallback;
g.useReducer = React.useReducer;
g.useContext = React.useContext;
g.createContext = React.createContext;
g.useId = React.useId;
