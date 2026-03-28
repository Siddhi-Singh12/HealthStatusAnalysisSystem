import { BrowserRouter, Routes, Route } from "react-router-dom";
import Login from "./pages/Login";
import HealthForm from "./pages/HealthForm";
import Dashboard from "./pages/Dashboard";
import axios from "axios";
import Terms from "./pages/Terms";
import Privacy from "./pages/Privacy";
import Signup from './pages/Signup';
axios.defaults.withCredentials = true;
function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Login />} />
        <Route path="/form" element={<HealthForm />} />
        <Route path="/dashboard" element={<Dashboard />} />
        <Route path="/terms" element={<Terms />} />
        <Route path="/privacy" element={<Privacy />} />
        <Route path="/signup" element={<Signup />} />
      </Routes>
    </BrowserRouter>
  );
}

export default App;
