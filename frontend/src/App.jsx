
import { Routes, Route, Navigate } from "react-router-dom";

import Login from "./pages/Login";
import Register from "./pages/Register";
import ProtectedRoute from "./routes/ProtectedRoute";

import RecruiterDashboard from "./pages/RecruiterDashboard";
import Jobs from "./pages/Jobs";
import Applications from "./pages/Applications";
import ApplicationDetails from "./pages/ApplicationDetails";

import InterviewerDashboard from "./pages/InterviewerDashboard";
import InterviewerApplicationDetails from "./pages/InterviewerApplicationDetails";

function Unauthorized() {
  return (
    <div>
      <h1>403 - Unauthorized</h1>
      <p>You do not have permission to access this page.</p>
    </div>
  );
}

function App() {
  return (
    <Routes>
      {/* Public routes */}
      <Route path="/login" element={<Login />} />
      <Route path="/register" element={<Register />} />

      {/* Recruiter routes */}
      <Route element={<ProtectedRoute allowedRoles={["RECRUITER"]} />}>
        <Route path="/dashboard" element={<RecruiterDashboard />} />
        <Route path="/jobs" element={<Jobs />} />
        <Route path="/applications" element={<Applications />} />
        <Route
          path="/applications/:applicationId"
          element={<ApplicationDetails />}
        />
      </Route>

      {/* Interviewer routes */}
      <Route element={<ProtectedRoute allowedRoles={["INTERVIEWER"]} />}>
        <Route
          path="/interviewer/dashboard"
          element={<InterviewerDashboard />}
        />
        <Route
          path="/interviewer/applications/:applicationId"
          element={<InterviewerApplicationDetails />}
        />
      </Route>

      <Route path="/unauthorized" element={<Unauthorized />} />
      <Route path="/" element={<Navigate to="/login" replace />} />
      <Route path="*" element={<Navigate to="/login" replace />} />
    </Routes>
  );
}

export default App;
