import React, { useEffect, useState } from "react";
import ReactDOM from "react-dom/client";
import liff from "@line/liff";

function App() {
  const [ready, setReady] = useState(false);
  const [name, setName] = useState<string>("");

  useEffect(() => {
    (async () => {
      await liff.init({ liffId: import.meta.env.VITE_LIFF_ID as string });
      if (!liff.isLoggedIn()) {
        liff.login();
        return;
      }
      const profile = await liff.getProfile();
      setName(profile.displayName);
      setReady(true);
    })().catch(console.error);
  }, []);

  if (!ready) return <div className="p-6">Loading LIFF…</div>;
  return <div className="p-6">สวัสดี {name}</div>;
}

ReactDOM.createRoot(document.getElementById("root")!).render(<App />);
