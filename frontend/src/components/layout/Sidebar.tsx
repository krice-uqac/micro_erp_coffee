// src/components/layout/Sidebar.tsx
import React from "react";
import { NavLink } from "react-router-dom";

const Sidebar: React.FC = () => {
  const base = "flex items-center px-4 py-2 rounded-lg text-sm font-medium";
  const active = "bg-slate-900 text-white";
  const inactive = "text-slate-700 hover:bg-slate-100 hover:text-slate-900";

  return (
    <aside className="flex h-full w-64 flex-col border-r border-slate-200 bg-white">
      <div className="px-4 py-4 text-lg font-semibold tracking-tight text-slate-900">
        ERP Coffee
      </div>
      <nav className="flex-1 space-y-1 px-2 py-2">
        <NavLink
          to="/"
          end
          className={({ isActive }) => `${base} ${isActive ? active : inactive}`}
        >
          Dashboard
        </NavLink>
        <NavLink
          to="/orders"
          className={({ isActive }) => `${base} ${isActive ? active : inactive}`}
        >
          Orders
        </NavLink>
        <NavLink
          to="/purchasing"
          className={({ isActive }) => `${base} ${isActive ? active : inactive}`}
        >
          Purchasing
        </NavLink>
        <NavLink
          to="/inventory"
          className={({ isActive }) => `${base} ${isActive ? active : inactive}`}
        >
          Inventory
        </NavLink>
      </nav>
    </aside>
  );
};

export default Sidebar;

