import { BrowserRouter, Routes, Route } from "react-router-dom";
import { Layout } from "@/components/Layout";
import { Dashboard } from "@/pages/Dashboard";
import { Services } from "@/pages/Services";
import { ServiceDetail } from "@/pages/ServiceDetail";
import { DeploymentDetail } from "@/pages/DeploymentDetail";
import { Environments } from "@/pages/Environments";

export function App() {
  return (
    <BrowserRouter>
      <Layout>
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/services" element={<Services />} />
          <Route path="/services/:id" element={<ServiceDetail />} />
          <Route path="/deployments/:id" element={<DeploymentDetail />} />
          <Route path="/environments" element={<Environments />} />
        </Routes>
      </Layout>
    </BrowserRouter>
  );
}
