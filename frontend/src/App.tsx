// src/App.tsx
import React from "react";
import { Routes, Route, Outlet } from "react-router-dom";
import AppLayout from "./components/layout/AppLayout";
import DashboardPage from "./pages/DashboardPage";
import OrdersPage from "./pages/OrdersPage";
import PurchasingPage from "./pages/PurchasingPage";
import InventoryPage from "./pages/InventoryPage";

const App: React.FC = () => {
  return (
    <Routes>
      {/* Layout wrapper route */}
      <Route element={<AppLayout><Outlet /></AppLayout>}>
        <Route path="/" element={<DashboardPage />} />
        <Route path="/orders" element={<OrdersPage />} />
        <Route path="/purchasing" element={<PurchasingPage />} />
        <Route path="/inventory" element={<InventoryPage />} />

        {/* Optional — handles unknown URLs */}
        <Route path="*" element={<div className="p-6">Page not found</div>} />
      </Route>
    </Routes>
  );
};

export default App;



