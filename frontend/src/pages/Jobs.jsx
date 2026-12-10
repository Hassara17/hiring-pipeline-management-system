
import { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";

import {
  Plus,
  RefreshCw,
  BriefcaseBusiness,
  LogOut,
} from "lucide-react";

import api from "../services/api";
import { useAuth } from "../context/useAuth";

function Jobs() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const [jobs, setJobs] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");
  const [showArchived, setShowArchived] = useState(false);
  const [creating, setCreating] = useState(false);

  const [formData, setFormData] = useState({
    title: "",
    department: "",
    description: "",
    status: "OPEN",
  });

  // Used by Refresh and job actions
  const fetchJobs = async () => {
    try {
      setLoading(true);
      setError("");

      const response = await api.get("/jobs/", {
        params: {
          include_archived: showArchived,
        },
      });

      setJobs(response.data);
    } catch (err) {
      setError(
        err.response?.data?.detail || "Unable to load jobs."
      );
    } finally {
      setLoading(false);
    }
  };

  // Initial loading and archived filter changes
  useEffect(() => {
    let active = true;

    const loadJobs = async () => {
      try {
        setError("");

        const response = await api.get("/jobs/", {
          params: {
            include_archived: showArchived,
          },
        });

        if (active) {
          setJobs(response.data);
        }
      } catch (err) {
        if (active) {
          setError(
            err.response?.data?.detail || "Unable to load jobs."
          );
        }
      } finally {
        if (active) {
          setLoading(false);
        }
      }
    };

    loadJobs();

    return () => {
      active = false;
    };
  }, [showArchived]);

  const handleLogout = () => {
    logout();
    navigate("/login", { replace: true });
  };

  const handleChange = (event) => {
    setFormData({
      ...formData,
      [event.target.name]: event.target.value,
    });
  };

  const handleCreateJob = async (event) => {
    event.preventDefault();
    setError("");
    setSuccess("");
    setCreating(true);

    try {
      await api.post("/jobs/", formData);

      setSuccess("Job created successfully!");

      setFormData({
        title: "",
        department: "",
        description: "",
        status: "OPEN",
      });

      await fetchJobs();
    } catch (err) {
      setError(
        err.response?.data?.detail || "Unable to create job."
      );
    } finally {
      setCreating(false);
    }
  };

  const handleArchive = async (jobId) => {
    try {
      setError("");
      setSuccess("");

      await api.patch(`/jobs/${jobId}/archive`);

      setSuccess("Job archived successfully!");
      await fetchJobs();
    } catch (err) {
      setError(
        err.response?.data?.detail || "Unable to archive job."
      );
    }
  };

  const handleRestore = async (jobId) => {
    try {
      setError("");
      setSuccess("");

      await api.patch(`/jobs/${jobId}/restore`);

      setSuccess("Job restored successfully!");
      await fetchJobs();
    } catch (err) {
      setError(
        err.response?.data?.detail || "Unable to restore job."
      );
    }
  };

  const handleStatusChange = async (job) => {
    const newStatus = job.status === "OPEN" ? "CLOSED" : "OPEN";

    try {
      setError("");
      setSuccess("");

      await api.patch(`/jobs/${job.id}`, {
        status: newStatus,
      });

      setSuccess(`Job status changed to ${newStatus}.`);
      await fetchJobs();
    } catch (err) {
      setError(
        err.response?.data?.detail || "Unable to update job status."
      );
    }
  };

  return (
    <div className="jobs-page">
      <header className="dashboard-header">
        <div>
          <h1>Hiring Pipeline</h1>
          <p>Recruitment Management System</p>
        </div>

        <div className="header-user">
          <nav className="dashboard-nav">
            <Link to="/dashboard" className="nav-link">
              Dashboard
            </Link>

            <Link to="/jobs" className="nav-link active">
              Jobs
            </Link>
          </nav>

          <div>
            <strong>{user?.full_name || "Recruiter"}</strong>
            <span>Recruiter</span>
          </div>

          <button
            className="logout-button"
            onClick={handleLogout}
          >
            <LogOut size={18} />
            Logout
          </button>
        </div>
      </header>

      <header className="jobs-header">
        <div>
          <h1>Job Management</h1>
          <p>Create and manage recruitment openings.</p>
        </div>

        <button
          className="refresh-button"
          onClick={fetchJobs}
          disabled={loading}
        >
          <RefreshCw size={16} />
          Refresh
        </button>
      </header>

      {error && <div className="error-message">{error}</div>}
      {success && <div className="success-message">{success}</div>}

      <section className="job-form-panel">
        <h2>
          <Plus size={20} />
          Create New Job
        </h2>

        <form onSubmit={handleCreateJob}>
          <div className="jobs-form-grid">
            <div className="form-group">
              <label htmlFor="title">Job Title</label>
              <input
                id="title"
                name="title"
                value={formData.title}
                onChange={handleChange}
                placeholder="e.g. Software Engineer"
                minLength={2}
                maxLength={150}
                required
              />
            </div>

            <div className="form-group">
              <label htmlFor="department">Department</label>
              <input
                id="department"
                name="department"
                value={formData.department}
                onChange={handleChange}
                placeholder="e.g. Engineering"
                minLength={2}
                maxLength={100}
                required
              />
            </div>
          </div>

          <div className="form-group">
            <label htmlFor="description">Job Description</label>
            <textarea
              id="description"
              name="description"
              value={formData.description}
              onChange={handleChange}
              placeholder="Enter job responsibilities and requirements..."
              minLength={10}
              rows={4}
              required
            />
          </div>

          <div className="form-group">
            <label htmlFor="status">Initial Status</label>
            <select
              id="status"
              name="status"
              value={formData.status}
              onChange={handleChange}
            >
              <option value="OPEN">Open</option>
              <option value="CLOSED">Closed</option>
            </select>
          </div>

          <button
            type="submit"
            className="create-job-button"
            disabled={creating}
          >
            <Plus size={17} />
            {creating ? "Creating..." : "Create Job"}
          </button>
        </form>
      </section>

      <section className="jobs-list-panel">
        <div className="jobs-list-heading">
          <div>
            <h2>Job Openings</h2>
            <p>{jobs.length} job(s) found</p>
          </div>

          <label className="archived-filter">
            <input
              type="checkbox"
              checked={showArchived}
              onChange={(event) =>
                setShowArchived(event.target.checked)
              }
            />
            Show archived jobs
          </label>
        </div>

        {loading ? (
          <p className="jobs-message">Loading jobs...</p>
        ) : jobs.length === 0 ? (
          <p className="jobs-message">No jobs found.</p>
        ) : (
          <div className="jobs-list">
            {jobs.map((job) => (
              <article className="job-card" key={job.id}>
                <div className="job-card-main">
                  <div className="job-icon">
                    <BriefcaseBusiness size={22} />
                  </div>

                  <div className="job-details">
                    <h3>{job.title}</h3>
                    <p>{job.department}</p>

                    <p className="job-description">
                      {job.description}
                    </p>

                    <div className="job-badges">
                      <span
                        className={`job-status ${job.status.toLowerCase()}`}
                      >
                        {job.status}
                      </span>

                      {job.is_archived && (
                        <span className="job-status archived">
                          ARCHIVED
                        </span>
                      )}
                    </div>
                  </div>
                </div>

                <div className="job-actions">
                  {!job.is_archived && (
                    <>
                      <button
                        className="job-action-button"
                        onClick={() => handleStatusChange(job)}
                      >
                        {job.status === "OPEN"
                          ? "Close Job"
                          : "Reopen Job"}
                      </button>

                      <button
                        className="job-action-button archive"
                        onClick={() => handleArchive(job.id)}
                      >
                        Archive
                      </button>
                    </>
                  )}

                  {job.is_archived && (
                    <button
                      className="job-action-button restore"
                      onClick={() => handleRestore(job.id)}
                    >
                      Restore
                    </button>
                  )}
                </div>
              </article>
            ))}
          </div>
        )}
      </section>
    </div>
  );
}

export default Jobs;
