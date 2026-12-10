
import { useEffect, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";

import {
  ArrowLeft,
  User,
  BriefcaseBusiness,
  RefreshCw,
  LogOut,
  Save,
  ArrowRight,
  XCircle,
  RotateCcw,
} from "lucide-react";

import api from "../services/api";
import { useAuth } from "../context/useAuth";
import InterviewManagement from "../components/InterviewManagement";

function ApplicationDetails() {
  const { applicationId } = useParams();
  const navigate = useNavigate();
  const { user, logout } = useAuth();

  const [application, setApplication] = useState(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  const [formData, setFormData] = useState({
    candidate_name: "",
    candidate_email: "",
    source: "",
    notes: "",
  });

  // Initial application loading
  useEffect(() => {
    let active = true;

    const loadApplication = async () => {
      try {
        const response = await api.get(
          `/applications/${applicationId}`
        );

        if (!active) return;

        setApplication(response.data);

        setFormData({
          candidate_name: response.data.candidate_name || "",
          candidate_email: response.data.candidate_email || "",
          source: response.data.source || "",
          notes: response.data.notes || "",
        });

        setError("");
      } catch (err) {
        if (!active) return;

        setError(
          err.response?.data?.detail ||
            "Unable to load application details."
        );
      } finally {
        if (active) {
          setLoading(false);
        }
      }
    };

    loadApplication();

    return () => {
      active = false;
    };
  }, [applicationId]);

  // Used by refresh and application actions
  const fetchApplication = async () => {
    try {
      setLoading(true);
      setError("");

      const response = await api.get(
        `/applications/${applicationId}`
      );

      setApplication(response.data);

      setFormData({
        candidate_name: response.data.candidate_name || "",
        candidate_email: response.data.candidate_email || "",
        source: response.data.source || "",
        notes: response.data.notes || "",
      });
    } catch (err) {
      setError(
        err.response?.data?.detail ||
          "Unable to load application details."
      );
    } finally {
      setLoading(false);
    }
  };

  const handleChange = (event) => {
    setFormData({
      ...formData,
      [event.target.name]: event.target.value,
    });
  };

  const handleUpdate = async (event) => {
    event.preventDefault();

    try {
      setSaving(true);
      setError("");
      setSuccess("");

      const response = await api.patch(
        `/applications/${applicationId}`,
        {
          candidate_name: formData.candidate_name,
          candidate_email: formData.candidate_email,
          source: formData.source || null,
          notes: formData.notes || null,
        }
      );

      setApplication(response.data);
      setSuccess("Candidate details updated successfully.");
    } catch (err) {
      setError(
        err.response?.data?.detail ||
          "Unable to update application."
      );
    } finally {
      setSaving(false);
    }
  };

  const handleAction = async (action) => {
    const messages = {
      advance: "Advance this application to the next stage?",
      reject: "Are you sure you want to reject this application?",
      reinstate: "Reinstate this application?",
    };

    if (!window.confirm(messages[action])) {
      return;
    }

    try {
      setError("");
      setSuccess("");

      if (action === "advance") {
        await api.post(`/applications/${applicationId}/advance`);
      } else if (action === "reject") {
        await api.post(
          `/applications/${applicationId}/reject`,
          { reason: "Rejected by recruiter" }
        );
      } else {
        await api.post(`/applications/${applicationId}/reinstate`);
      }

      await fetchApplication();
      setSuccess("Application stage updated successfully.");
    } catch (err) {
      setError(
        err.response?.data?.detail ||
          "Unable to update application stage."
      );
    }
  };

  const handleLogout = () => {
    logout();
    navigate("/login", { replace: true });
  };

  const formatDate = (value) => {
    if (!value) return "Not available";

    return new Date(value).toLocaleString("en-IN", {
      day: "2-digit",
      month: "short",
      year: "numeric",
      hour: "2-digit",
      minute: "2-digit",
    });
  };

  if (loading) {
    return (
      <div className="applications-message">
        Loading application...
      </div>
    );
  }

  if (!application) {
    return (
      <div className="applications-message">
        <p>{error || "Application not found."}</p>
        <Link to="/applications">Back to Applications</Link>
      </div>
    );
  }

  const isRejected = application.current_stage === "REJECTED";
  const isHired = application.current_stage === "HIRED";

  return (
    <div className="details-page">
      <header className="dashboard-header">
        <div className="header-brand">
          <BriefcaseBusiness size={25} />
          <div>
            <h1>Hiring Pipeline</h1>
            <p>Recruitment Management System</p>
          </div>
        </div>

        <nav className="header-nav">
          <Link to="/dashboard">Dashboard</Link>
          <Link to="/jobs">Jobs</Link>
          <Link to="/applications">Applications</Link>
        </nav>

        <div className="header-user">
          <span>{user?.full_name || "Recruiter"}</span>
          <button onClick={handleLogout} className="logout-button">
            <LogOut size={16} /> Logout
          </button>
        </div>
      </header>

      <main className="details-main">
        <Link to="/applications" className="back-link">
          <ArrowLeft size={17} /> Back to Applications
        </Link>

        <div className="details-heading">
          <div>
            <h2>Application Details</h2>
            <p>Application #{application.id}</p>
          </div>

          <span
            className={`application-stage ${application.current_stage.toLowerCase()}`}
          >
            {application.current_stage}
          </span>
        </div>

        {error && <div className="error-message">{error}</div>}
        {success && <div className="success-message">{success}</div>}

        <section className="details-card">
          <h3>
            <User size={19} /> Candidate Information
          </h3>

          <form onSubmit={handleUpdate}>
            <div className="details-form-grid">
              <div>
                <label>Candidate Name</label>
                <input
                  name="candidate_name"
                  value={formData.candidate_name}
                  onChange={handleChange}
                  minLength={2}
                  maxLength={150}
                  required
                />
              </div>

              <div>
                <label>Email Address</label>
                <input
                  type="email"
                  name="candidate_email"
                  value={formData.candidate_email}
                  onChange={handleChange}
                  required
                />
              </div>

              <div>
                <label>Application Source</label>
                <input
                  name="source"
                  value={formData.source}
                  onChange={handleChange}
                  maxLength={100}
                />
              </div>

              <div>
                <label>Job ID</label>
                <input value={`#${application.job_id}`} disabled />
              </div>

              <div className="details-full-width">
                <label>Recruiter Notes</label>
                <textarea
                  name="notes"
                  value={formData.notes}
                  onChange={handleChange}
                  rows={4}
                />
              </div>
            </div>

            <button
              type="submit"
              className="details-save-button"
              disabled={saving}
            >
              <Save size={16} />
              {saving ? "Saving..." : "Save Changes"}
            </button>
          </form>
        </section>

        <section className="details-card">
          <h3>
            <BriefcaseBusiness size={19} /> Recruitment Information
          </h3>

          <div className="details-information-grid">
            <div>
              <span>Current Stage</span>
              <strong>{application.current_stage}</strong>
            </div>

            <div>
              <span>Previously Rejected From</span>
              <strong>{application.rejected_from_stage || "N/A"}</strong>
            </div>

            <div>
              <span>Applied Date</span>
              <strong>{formatDate(application.applied_at)}</strong>
            </div>

            <div>
              <span>Stage Entered At</span>
              <strong>{formatDate(application.stage_entered_at)}</strong>
            </div>

            <div>
              <span>Last Updated</span>
              <strong>{formatDate(application.updated_at)}</strong>
            </div>
          </div>
        </section>

        <InterviewManagement applicationId={application.id} />

        <section className="details-card">
          <h3>Application Actions</h3>

          <div className="details-actions">
            {!isRejected && !isHired && (
              <button
                className="advance-button"
                onClick={() => handleAction("advance")}
              >
                <ArrowRight size={16} /> Advance Stage
              </button>
            )}

            {!isRejected && (
              <button
                className="reject-button"
                onClick={() => handleAction("reject")}
              >
                <XCircle size={16} /> Reject Application
              </button>
            )}

            {isRejected && (
              <button
                className="reinstate-button"
                onClick={() => handleAction("reinstate")}
              >
                <RotateCcw size={16} /> Reinstate Application
              </button>
            )}

            <button
              className="refresh-button"
              onClick={fetchApplication}
            >
              <RefreshCw size={16} /> Refresh
            </button>
          </div>
        </section>
      </main>
    </div>
  );
}

export default ApplicationDetails;
