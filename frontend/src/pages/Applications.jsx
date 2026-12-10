
import { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";

import {
  Users,
  Search,
  RefreshCw,
  LogOut,
  ChevronLeft,
  ChevronRight,
  Eye,
  Download,
  ArrowRight,
  XCircle,
  UserPlus,
  Plus,
  X,
} from "lucide-react";

import api from "../services/api";
import { useAuth } from "../context/useAuth";

const stages = [
  "APPLIED",
  "SCREENING",
  "INTERVIEW",
  "OFFER",
  "HIRED",
  "REJECTED",
];

const initialApplicantForm = {
  candidate_name: "",
  candidate_email: "",
  job_id: "",
  source: "",
  notes: "",
};

function Applications() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const [applications, setApplications] = useState([]);
  const [jobs, setJobs] = useState([]);

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [pageSize] = useState(10);
  const [totalPages, setTotalPages] = useState(0);

  const [selectedIds, setSelectedIds] = useState([]);
  const [bulkLoading, setBulkLoading] = useState(false);
  const [exportLoading, setExportLoading] = useState(false);
  const [bulkReason, setBulkReason] = useState("");
  const [bulkResults, setBulkResults] = useState(null);

  // Add applicant form state
  const [showApplicantForm, setShowApplicantForm] = useState(false);
  const [applicantForm, setApplicantForm] = useState(initialApplicantForm);
  const [creatingApplicant, setCreatingApplicant] = useState(false);

  const [filters, setFilters] = useState({
    search: "",
    job_id: "",
    stage: "",
    source: "",
    sort_by: "applied_at",
    sort_order: "desc",
  });

  const [appliedFilters, setAppliedFilters] = useState(filters);

  // Only active, open jobs can receive new applications
  const availableJobs = jobs.filter(
    (job) => !job.is_archived && job.status === "OPEN"
  );

  // Load available jobs
  useEffect(() => {
    let active = true;

    const loadJobs = async () => {
      try {
        const response = await api.get("/jobs/");

        if (active) {
          setJobs(Array.isArray(response.data) ? response.data : []);
        }
      } catch (err) {
        if (active) {
          console.error("Unable to load jobs:", err);
        }
      }
    };

    loadJobs();

    return () => {
      active = false;
    };
  }, []);

  // Load applications whenever the page or applied filters change
  useEffect(() => {
    let active = true;

    const loadApplications = async () => {
      try {
        const params = {
          page,
          page_size: pageSize,
          sort_by: appliedFilters.sort_by,
          sort_order: appliedFilters.sort_order,
        };

        Object.entries(appliedFilters).forEach(([key, value]) => {
          if (value && key !== "sort_by" && key !== "sort_order") {
            params[key] = value;
          }
        });

        const response = await api.get("/applications/", { params });

        if (!active) return;

        setApplications(response.data.results);
        setTotal(response.data.total);
        setTotalPages(response.data.total_pages);
        setError("");
      } catch (err) {
        if (!active) return;

        setError(
          err.response?.data?.detail ||
            "Unable to load applications."
        );
      } finally {
        if (active) {
          setLoading(false);
        }
      }
    };

    loadApplications();

    return () => {
      active = false;
    };
  }, [page, pageSize, appliedFilters]);

  // Refresh applications using current filters
  const fetchApplications = async () => {
    try {
      setLoading(true);
      setError("");

      const params = {
        page,
        page_size: pageSize,
        sort_by: appliedFilters.sort_by,
        sort_order: appliedFilters.sort_order,
      };

      Object.entries(appliedFilters).forEach(([key, value]) => {
        if (value && key !== "sort_by" && key !== "sort_order") {
          params[key] = value;
        }
      });

      const response = await api.get("/applications/", { params });

      setApplications(response.data.results);
      setTotal(response.data.total);
      setTotalPages(response.data.total_pages);
    } catch (err) {
      setError(
        err.response?.data?.detail ||
          "Unable to load applications."
      );
    } finally {
      setLoading(false);
    }
  };

  // Applicant form handlers
  const handleApplicantFormChange = (event) => {
    const { name, value } = event.target;

    setApplicantForm((current) => ({
      ...current,
      [name]: value,
    }));
  };

  const handleAddApplicant = async (event) => {
    event.preventDefault();

    if (!applicantForm.job_id) {
      setError("Please select a job position.");
      return;
    }

    try {
      setCreatingApplicant(true);
      setError("");
      setSuccess("");

      const payload = {
        job_id: Number(applicantForm.job_id),
        candidate_name: applicantForm.candidate_name.trim(),
        candidate_email: applicantForm.candidate_email.trim(),
        source: applicantForm.source.trim() || null,
        notes: applicantForm.notes.trim() || null,
      };

      await api.post("/applications/", payload);

      setApplicantForm(initialApplicantForm);
      setShowApplicantForm(false);
      setSelectedIds([]);
      setBulkResults(null);

      setSuccess("Applicant added successfully. The application has been placed in the APPLIED stage.");

      // Return to the first page so the newest application is visible
      if (page !== 1) {
        setPage(1);
      } else {
        await fetchApplications();
      }
    } catch (err) {
      setError(
        err.response?.data?.detail ||
          "Unable to add applicant. Please check the details and try again."
      );
    } finally {
      setCreatingApplicant(false);
    }
  };

  const handleCloseApplicantForm = () => {
    setShowApplicantForm(false);
    setApplicantForm(initialApplicantForm);
    setError("");
  };

  const handleLogout = () => {
    logout();
    navigate("/login", { replace: true });
  };

  const handleFilterChange = (event) => {
    setFilters({
      ...filters,
      [event.target.name]: event.target.value,
    });
  };

  const handleSearch = (event) => {
    event.preventDefault();
    setPage(1);
    setLoading(true);
    setSelectedIds([]);
    setBulkResults(null);
    setAppliedFilters({ ...filters });
  };

  const handleReset = () => {
    const resetFilters = {
      search: "",
      job_id: "",
      stage: "",
      source: "",
      sort_by: "applied_at",
      sort_order: "desc",
    };

    setFilters(resetFilters);
    setAppliedFilters(resetFilters);
    setPage(1);
    setLoading(true);
    setSelectedIds([]);
    setBulkResults(null);
  };

  const formatDate = (dateValue) => {
    if (!dateValue) return "—";

    return new Date(dateValue).toLocaleDateString("en-IN", {
      day: "2-digit",
      month: "short",
      year: "numeric",
    });
  };

  const currentPageIds = applications.map(
    (application) => application.id
  );

  const allCurrentPageSelected =
    currentPageIds.length > 0 &&
    currentPageIds.every((id) => selectedIds.includes(id));

  const handleSelectOne = (applicationId) => {
    setSelectedIds((current) =>
      current.includes(applicationId)
        ? current.filter((id) => id !== applicationId)
        : [...current, applicationId]
    );
  };

  const handleSelectAll = () => {
    if (allCurrentPageSelected) {
      setSelectedIds((current) =>
        current.filter((id) => !currentPageIds.includes(id))
      );
    } else {
      setSelectedIds((current) =>
        [...new Set([...current, ...currentPageIds])]
      );
    }
  };

  const handleBulkAction = async (action) => {
    if (selectedIds.length === 0) {
      setError("Select at least one application.");
      return;
    }

    const actionLabel = action === "ADVANCE" ? "advance" : "reject";

    const confirmed = window.confirm(
      `Are you sure you want to ${actionLabel} ${selectedIds.length} selected application(s)?`
    );

    if (!confirmed) return;

    try {
      setBulkLoading(true);
      setError("");
      setSuccess("");
      setBulkResults(null);

      const payload = {
        application_ids: selectedIds,
        action,
      };

      if (bulkReason.trim()) {
        payload.reason = bulkReason.trim();
      }

      const response = await api.post(
        "/applications/bulk-action",
        payload
      );

      setBulkResults(response.data);

      if (response.data.failed === 0) {
        setSuccess(
          `Successfully processed all ${response.data.succeeded} application(s).`
        );
      } else {
        setSuccess(
          `Processed ${response.data.succeeded} application(s); ${response.data.failed} failed.`
        );
      }

      setSelectedIds([]);
      setBulkReason("");

      await fetchApplications();
    } catch (err) {
      setError(
        err.response?.data?.detail ||
          "Unable to process bulk application action."
      );
    } finally {
      setBulkLoading(false);
    }
  };

  const handleExportCSV = async () => {
    try {
      setExportLoading(true);
      setError("");

      const response = await api.get(
        "/applications/export/csv",
        { responseType: "blob" }
      );

      const blob = new Blob([response.data], {
        type: "text/csv;charset=utf-8;",
      });

      const downloadUrl = window.URL.createObjectURL(blob);
      const link = document.createElement("a");

      link.href = downloadUrl;
      link.download = "open_applications.csv";

      document.body.appendChild(link);
      link.click();
      link.remove();

      window.URL.revokeObjectURL(downloadUrl);

      setSuccess("CSV export downloaded successfully.");
    } catch (err) {
      setError(
        err.response?.data?.detail ||
          "Unable to export applications."
      );
    } finally {
      setExportLoading(false);
    }
  };

  return (
    <div className="applications-page">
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

            <Link to="/jobs" className="nav-link">
              Jobs
            </Link>

            <Link to="/applications" className="nav-link active">
              Applications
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

      <main className="applications-main">
        <div className="applications-heading">
          <div>
            <h2>
              <Users size={25} />
              Application Management
            </h2>
            <p>Manage candidates and track recruitment progress.</p>
          </div>

          <div className="application-heading-actions">
            <button
              className="search-button"
              onClick={() => {
                setError("");
                setSuccess("");
                setShowApplicantForm((current) => !current);
              }}
            >
              <UserPlus size={16} />
              Add Applicant
            </button>

            <button
              className="refresh-button"
              onClick={fetchApplications}
              disabled={loading || bulkLoading}
            >
              <RefreshCw size={16} />
              Refresh
            </button>

            <button
              className="export-button"
              onClick={handleExportCSV}
              disabled={exportLoading}
            >
              <Download size={16} />
              {exportLoading ? "Exporting..." : "Export CSV"}
            </button>
          </div>
        </div>

        {/* Add Applicant Form */}
        {showApplicantForm && (
          <section className="application-filter-panel add-applicant-panel">
            <div className="applications-table-heading">
              <div>
                <h3>
                  <UserPlus size={20} />
                  Add New Applicant
                </h3>
                <p>
                  Enter candidate information and select an open job
                  position.
                </p>
              </div>

              <button
                type="button"
                className="reset-button"
                onClick={handleCloseApplicantForm}
                disabled={creatingApplicant}
              >
                <X size={16} />
                Close
              </button>
            </div>

            <form onSubmit={handleAddApplicant}>
              <div className="application-filter-grid">
                <div className="form-group">
                  <label htmlFor="candidate_name">
                    Candidate Name *
                  </label>
                  <input
                    id="candidate_name"
                    name="candidate_name"
                    type="text"
                    value={applicantForm.candidate_name}
                    onChange={handleApplicantFormChange}
                    placeholder="Enter candidate full name"
                    minLength={2}
                    maxLength={150}
                    required
                  />
                </div>

                <div className="form-group">
                  <label htmlFor="candidate_email">
                    Candidate Email *
                  </label>
                  <input
                    id="candidate_email"
                    name="candidate_email"
                    type="email"
                    value={applicantForm.candidate_email}
                    onChange={handleApplicantFormChange}
                    placeholder="candidate@example.com"
                    required
                  />
                </div>

                <div className="form-group">
                  <label htmlFor="applicant_job_id">
                    Job Position *
                  </label>
                  <select
                    id="applicant_job_id"
                    name="job_id"
                    value={applicantForm.job_id}
                    onChange={handleApplicantFormChange}
                    required
                  >
                    <option value="">Select a job position</option>
                    {availableJobs.map((job) => (
                      <option key={job.id} value={job.id}>
                        {job.title} (Job #{job.id})
                      </option>
                    ))}
                  </select>

                  {availableJobs.length === 0 && (
                    <small>
                      No open job positions available. Create or reopen
                      a job before adding an applicant.
                    </small>
                  )}
                </div>

                <div className="form-group">
                  <label htmlFor="applicant_source">
                    Application Source
                  </label>
                  <input
                    id="applicant_source"
                    name="source"
                    type="text"
                    value={applicantForm.source}
                    onChange={handleApplicantFormChange}
                    placeholder="e.g. LinkedIn, Referral, Website"
                    maxLength={100}
                  />
                </div>

                <div className="form-group">
                  <label htmlFor="applicant_notes">
                    Notes
                  </label>
                  <textarea
                    id="applicant_notes"
                    name="notes"
                    value={applicantForm.notes}
                    onChange={handleApplicantFormChange}
                    placeholder="Enter additional candidate information..."
                    rows={4}
                  />
                </div>
              </div>

              <div className="application-filter-actions">
                <button
                  type="submit"
                  className="search-button"
                  disabled={
                    creatingApplicant || availableJobs.length === 0
                  }
                >
                  <Plus size={17} />
                  {creatingApplicant ? "Adding Applicant..." : "Save Applicant"}
                </button>

                <button
                  type="button"
                  className="reset-button"
                  onClick={handleCloseApplicantForm}
                  disabled={creatingApplicant}
                >
                  Cancel
                </button>
              </div>

              <p>
                <strong>Initial Stage:</strong> APPLIED
              </p>
            </form>
          </section>
        )}

        <section className="application-summary">
          <div>
            <p>Total Applications</p>
            <h3>{total}</h3>
          </div>
        </section>

        <section className="application-filter-panel">
          <h3>Search and Filter Applications</h3>

          <form onSubmit={handleSearch}>
            <div className="application-filter-grid">
              <div className="form-group">
                <label htmlFor="search">Candidate Search</label>
                <input
                  id="search"
                  name="search"
                  value={filters.search}
                  onChange={handleFilterChange}
                  placeholder="Search name or email"
                />
              </div>

              <div className="form-group">
                <label htmlFor="job_id">Job Position</label>
                <select
                  id="job_id"
                  name="job_id"
                  value={filters.job_id}
                  onChange={handleFilterChange}
                >
                  <option value="">All Jobs</option>
                  {jobs.map((job) => (
                    <option key={job.id} value={job.id}>
                      {job.title}
                    </option>
                  ))}
                </select>
              </div>

              <div className="form-group">
                <label htmlFor="stage">Recruitment Stage</label>
                <select
                  id="stage"
                  name="stage"
                  value={filters.stage}
                  onChange={handleFilterChange}
                >
                  <option value="">All Stages</option>
                  {stages.map((stage) => (
                    <option key={stage} value={stage}>
                      {stage}
                    </option>
                  ))}
                </select>
              </div>

              <div className="form-group">
                <label htmlFor="source">Application Source</label>
                <input
                  id="source"
                  name="source"
                  value={filters.source}
                  onChange={handleFilterChange}
                  placeholder="Enter source"
                />
              </div>

              <div className="form-group">
                <label htmlFor="sort_by">Sort By</label>
                <select
                  id="sort_by"
                  name="sort_by"
                  value={filters.sort_by}
                  onChange={handleFilterChange}
                >
                  <option value="applied_at">Application Date</option>
                  <option value="stage">Recruitment Stage</option>
                  <option value="updated_at">Last Updated</option>
                </select>
              </div>

              <div className="form-group">
                <label htmlFor="sort_order">Sort Order</label>
                <select
                  id="sort_order"
                  name="sort_order"
                  value={filters.sort_order}
                  onChange={handleFilterChange}
                >
                  <option value="desc">Descending</option>
                  <option value="asc">Ascending</option>
                </select>
              </div>
            </div>

            <div className="application-filter-actions">
              <button type="submit" className="search-button">
                <Search size={17} />
                Apply Filters
              </button>

              <button
                type="button"
                className="reset-button"
                onClick={handleReset}
              >
                Reset Filters
              </button>
            </div>
          </form>
        </section>

        {error && <div className="error-message">{error}</div>}
        {success && <div className="success-message">{success}</div>}

        {bulkResults && (
          <section className="bulk-results-panel">
            <h3>Bulk Action Results</h3>
            <p>
              Total: {bulkResults.total} | Successful:{" "}
              {bulkResults.succeeded} | Failed: {bulkResults.failed}
            </p>

            <div className="bulk-results-list">
              {bulkResults.results?.map((result) => (
                <div
                  className="bulk-result-item"
                  key={result.application_id}
                >
                  <span>
                    Application #{result.application_id}
                  </span>

                  <span>
                    {result.success ? "Success" : "Failed"} —{" "}
                    {result.message}
                  </span>

                  {result.current_stage && (
                    <strong>{result.current_stage}</strong>
                  )}
                </div>
              ))}
            </div>
          </section>
        )}

        <section className="bulk-action-panel">
          <div>
            <h3>Bulk Application Actions</h3>
            <p>
              {selectedIds.length} application(s) selected on this
              page or previously selected pages.
            </p>
          </div>

          <div className="bulk-action-controls">
            <div className="form-group bulk-reason-field">
              <label htmlFor="bulkReason">
                Reason (optional)
              </label>
              <input
                id="bulkReason"
                value={bulkReason}
                onChange={(event) =>
                  setBulkReason(event.target.value)
                }
                maxLength={500}
                placeholder="Enter a reason"
              />
            </div>

            <button
              className="bulk-advance-button"
              onClick={() => handleBulkAction("ADVANCE")}
              disabled={selectedIds.length === 0 || bulkLoading}
            >
              <ArrowRight size={16} />
              {bulkLoading ? "Processing..." : "Bulk Advance"}
            </button>

            <button
              className="bulk-reject-button"
              onClick={() => handleBulkAction("REJECT")}
              disabled={selectedIds.length === 0 || bulkLoading}
            >
              <XCircle size={16} />
              Bulk Reject
            </button>
          </div>
        </section>

        <section className="applications-table-panel">
          <div className="applications-table-heading">
            <h3>Candidate Applications</h3>
            <span>{total} records</span>
          </div>

          {loading ? (
            <p className="applications-message">
              Loading applications...
            </p>
          ) : applications.length === 0 ? (
            <p className="applications-message">
              No applications found.
            </p>
          ) : (
            <div className="applications-table-wrapper">
              <table className="applications-table">
                <thead>
                  <tr>
                    <th>
                      <input
                        type="checkbox"
                        aria-label="Select all applications on this page"
                        checked={allCurrentPageSelected}
                        onChange={handleSelectAll}
                      />
                    </th>
                    <th>Candidate</th>
                    <th>Email</th>
                    <th>Job ID</th>
                    <th>Source</th>
                    <th>Stage</th>
                    <th>Applied Date</th>
                    <th>Action</th>
                  </tr>
                </thead>

                <tbody>
                  {applications.map((application) => (
                    <tr key={application.id}>
                      <td>
                        <input
                          type="checkbox"
                          aria-label={`Select application ${application.id}`}
                          checked={selectedIds.includes(application.id)}
                          onChange={() =>
                            handleSelectOne(application.id)
                          }
                        />
                      </td>

                      <td>
                        <strong>{application.candidate_name}</strong>
                      </td>

                      <td>{application.candidate_email}</td>
                      <td>#{application.job_id}</td>
                      <td>{application.source || "—"}</td>

                      <td>
                        <span
                          className={`application-stage ${application.current_stage.toLowerCase()}`}
                        >
                          {application.current_stage}
                        </span>
                      </td>

                      <td>{formatDate(application.applied_at)}</td>

                      <td>
                        <Link
                          to={`/applications/${application.id}`}
                          className="view-details-button"
                        >
                          <Eye size={15} />
                          View Details
                        </Link>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}

          <div className="applications-pagination">
            <p>
              Showing {applications.length} of {total} applications
            </p>

            <div>
              <button
                className="pagination-button"
                disabled={page <= 1 || loading}
                onClick={() => {
                  setLoading(true);
                  setPage((current) => current - 1);
                }}
              >
                <ChevronLeft size={17} />
                Previous
              </button>

              <span>
                Page {page} of {Math.max(totalPages, 1)}
              </span>

              <button
                className="pagination-button"
                disabled={page >= totalPages || loading}
                onClick={() => {
                  setLoading(true);
                  setPage((current) => current + 1);
                }}
              >
                Next
                <ChevronRight size={17} />
              </button>
            </div>
          </div>
        </section>
      </main>
    </div>
  );
}

export default Applications;
