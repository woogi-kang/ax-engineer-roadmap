import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { demos } from "./demos";

const q = new URLSearchParams(location.search);
const Demo = demos[q.get("d") ?? "counter"];
const app = <Demo />;
createRoot(document.getElementById("root")!).render(
  q.get("strict") ? <StrictMode>{app}</StrictMode> : app,
);
