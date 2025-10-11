import React from "react";
import { createRoot } from "react-dom/client";

function App() {
  return (
    <div style={{ padding: 16, fontFamily: "system-ui, sans-serif" }}>
      <h1>loa-budget</h1>
      <p>Frontend is running. Configure LIFF & API next.</p>
      <ul>
        <li>VITE_LIFF_ID: {import.meta.env.VITE_LIFF_ID || "(not set)"}</li>
        <li>VITE_BACKEND_BASE: {import.meta.env.VITE_BACKEND_BASE || "(not set)"}</li>
      </ul>
    </div>
  );
}

createRoot(document.getElementById("root")).render(<App />);
