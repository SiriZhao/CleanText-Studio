import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import App from "./App";
import "./app.css";
import appIcon from "../../assets/icon.svg";

const root = document.getElementById("root");

if (!root) {
  throw new Error("The CleanText Studio application root is missing.");
}

const favicon = document.querySelector<HTMLLinkElement>('link[rel="icon"]');
if (favicon) favicon.href = appIcon;

createRoot(root).render(
  <StrictMode>
    <App />
  </StrictMode>,
);
