
import { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import {
  CalendarDays,
  Clock,
  LogOut,
  RefreshCw,
  User,
  BriefcaseBusiness,
  MessageSquare,
} from "lucide-react";

import api from "../services/api";
import { useAuth } from "../context/useAuth";

function InterviewerDashboard() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const [applications, setApplications] = useState([]);
  const [interviews, setInterviews] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  // Used by the Refresh button
  const fetchData = async () => {
    try {
      setLoading(true);
      setError("");

      const [applicationsResponse, interviewsResponse] =
        await Promise.all([
          api.get("/interviews/assigned-applications"),
          api.get("/interviews/my-interviews"),
        ]);

      setApplications(applicationsResponse.data);
      setInterviews(interviewsResponse.data);
    } catch (err) {
      setError(
        err.response?.data?.detail ||
          "Unable to load interviewer dashboard."
      );
    } finally {
      setLoading(false);
    }
  };

  // Initial loading
  useEffect(() => {
    let active = true;

    const loadDashboard = async () => {
      try {
        setError("");

        const [applicationsResponse, interviewsResponse] =
          await Promise.all([
            api.get("/interviews/assigned-applications"),
            api.get("/interviews/my-interviews"),
          ]);

        if (!active) return;

        setApplications(applicationsResponse.data);
        setInterviews(interviewsResponse.data);
      } catch (err) {
        if (!active) return;

        setError(
          err.response?.data?.detail ||
            "Unable to load interviewer dashboard."
        );
      } finally {
        if (active) {
          setLoading(false);
        }
      }
    };

    loadDashboard();

    return () => {
      active = false;
    };
  }, []);

  const handleLogout = () => {
    logout();
    navigate("/login", { replace: true });
  };

  const formatDate = (date) =>
    new Date(date).toLocaleString("en-IN", {
      dateStyle: "medium",
      timeStyle: "short",
    });

  return (
    <div className="dashboard-layout">
      <header className="dashboard-header">
        <div>
          <h1>Hiring Pipeline</h1>
          <p>Interviewer Portal</p>
        </div>

        <div className="header-user">
          <div>
            <strong>{user?.full_name || "Interviewer"}</strong>
            <span>Interviewer</span>
          </div>

          <button className="logout-button" onClick={handleLogout}>
            <LogOut size={18} />
            Logout
          </button>
        </div>
      </header>

      <main className="dashboard-main">
        <div className="dashboard-welcome">
          <div>
            <h2>Interviewer Dashboard</h2>
            <p>Review your assigned candidates and interviews.</p>
          </div>

          <button
            className="refresh-button"
            onClick={fetchData}
            disabled={loading}
          >
            <RefreshCw size={16} />
            Refresh
          </button>
        </div>

        {error && <div className="error-message">{error}</div>}

        {loading ? (
          <p className="dashboard-loading">Loading dashboard...</p>
        ) : (
          <>
            <section className="stats-grid">
              <div className="stat-card">
                <div className="stat-icon blue">
                  <UsersIcon />
                </div>
                <div>
                  <p>Assigned Applications</p>
                  <h3>{applications.length}</h3>
                </div>
              </div>

              <div className="stat-card">
                <div className="stat-icon purple">
                  <CalendarDays size={23} />
                </div>
                <div>
                  <p>My Interviews</p>
                  <h3>{interviews.length}</h3>
                </div>
              </div>
            </section>

            <section className="dashboard-panel">
              <h3>
                <User size={19} /> Assigned Applications
              </h3>

              {applications.length === 0 ? (
                <p>No applications assigned yet.</p>
              ) : (
                <div className="interviewer-application-list">
                  {applications.map((application) => (
                    <article
                      className="interviewer-application-card"
                      key={application.id}
                    >
                      <div>
                        <h4>{application.candidate_name}</h4>
                        <p>{application.candidate_email}</p>
                        <p>
                          <BriefcaseBusiness size={14} />
                          Job ID: {application.job_id}
                        </p>
                        <p>Source: {application.source}</p>
                        <p>Stage: {application.current_stage}</p>
                      </div>

                      <Link
                        to={`/interviewer/applications/${application.id}`}
                        className="view-details-button"
                      >
                        <MessageSquare size={15} />
                        View Details
                      </Link>
                    </article>
                  ))}
                </div>
              )}
            </section>

            <section className="dashboard-panel">
              <h3>
                <CalendarDays size={19} /> My Interviews
              </h3>

              {interviews.length === 0 ? (
                <p>No interviews scheduled.</p>
              ) : (
                <div className="interviewer-application-list">
                  {interviews.map((interview) => (
                    <article
                      className="interviewer-application-card"
                      key={interview.id}
                    >
                      <div>
                        <h4>{interview.interview_type} Interview</h4>
                        <p>
                          <Clock size={14} />
                          {formatDate(interview.scheduled_at)}
                        </p>
                        <p>
                          Duration: {interview.duration_minutes} minutes
                        </p>
                        <p>Status: {interview.status}</p>

                        {interview.status === "SCHEDULED" &&
                          interview.meeting_link && (
                            <a
                              href={interview.meeting_link}
                              target="_blank"
                              rel="noreferrer"
                            >
                              Join Meeting
                            </a>
                          )}
                      </div>
                    </article>
                  ))}
                </div>
              )}
            </section>
          </>
        )}
      </main>
    </div>
  );
}

function UsersIcon() {
  return <User size={23} />;
}

export default InterviewerDashboard;
