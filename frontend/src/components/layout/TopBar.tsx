// src/components/layout/TopBar.tsx
import React from "react";

const TopBar: React.FC = () => (
  <header className="flex h-12 items-center justify-between border-b border-slate-200 bg-white/80 px-4 backdrop-blur">
    <h1 className="text-sm font-semibold tracking-tight text-slate-900">
      ERP Coffee Console
    </h1>
    <div className="text-xs text-slate-500">
      Backend: <span className="font-mono">/api</span>
    </div>
  </header>
);

export default TopBar;

