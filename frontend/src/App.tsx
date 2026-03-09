import React from "react";
import { Dashboard } from "./components/Dashboard";

export const App: React.FC = () => {
  return (
    <div className="app-shell">
      <header className="app-header">
        <div className="app-header-left">
          <div className="app-logo">Riveria</div>
          <div className="app-title">
            <h1>Banker Outreach</h1>
            <p>Surfacing the next best banker to call.</p>
          </div>
        </div>
        <div className="app-header-right">
          <span className="app-badge">MVP</span>
        </div>
      </header>
      <main className="app-main">
        <Dashboard />
      </main>
    </div>
  );
};

