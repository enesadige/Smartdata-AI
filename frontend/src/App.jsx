import { Routes, Route, Navigate } from 'react-router-dom'
import LandingPage from './pages/LandingPage'
import LoginPage from './pages/LoginPage'
import RegisterPage from './pages/RegisterPage'
import DashboardPage from './pages/DashboardPage'
import UploadPage from './pages/UploadPage'
import DatasetsPage from './pages/DatasetsPage'
import ReportsPage from './pages/ReportsPage'
import WizardPage from './pages/WizardPage'
import AdminDashboardPage from './pages/AdminDashboardPage'

function App() {
  return (
    <Routes>
      <Route path="/" element={<LandingPage />} />
      <Route path="/login" element={<LoginPage />} />
      <Route path="/register" element={<RegisterPage />} />
      <Route path="/dashboard" element={<DashboardPage />} />
      <Route path="/upload" element={<UploadPage />} />
      <Route path="/datasets" element={<DatasetsPage />} />
      <Route path="/reports" element={<ReportsPage />} />
      <Route path="/wizard/:sessionId" element={<WizardPage />} />
      <Route path="/admin-dashboard" element={<AdminDashboardPage />} />
    </Routes>
  )
}

export default App
