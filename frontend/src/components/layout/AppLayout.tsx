// src/components/layout/AppLayout.tsx
import React from "react";
import Sidebar from "./Sidebar";
import TopBar from "./TopBar";

interface Props {
  children: React.ReactNode;
}

const AppLayout: React.FC<Props> = ({ children }) => (
  <div className="flex h-screen w-screen bg-slate-100 text-slate-900">
    <Sidebar />
    <div className="flex min-w-0 flex-1 flex-col">
      <TopBar />
      <main className="h-full overflow-y-auto px-6 py-4">{children}</main>
    </div>
  </div>
);

export default AppLayout;

