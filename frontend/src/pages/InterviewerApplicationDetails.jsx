
import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import {
  ArrowLeft,
  User,
  CalendarDays,
  Clock,
  MessageSquare,
  Send,
  RefreshCw,
} from "lucide-react";

import api from "../services/api";

function InterviewerApplicationDetails() {
  const { applicationId } = useParams();

  const [application, setApplication] = useState(null);
  const [interviews, setInterviews] = useState([]);
  const [rating, setRating] = useState(5);
  const [comments, setComments] = useState("");
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  // Initial data loading
  useEffect(() => {
    let active = true;

    const loadData = async () => {
      try {
        const [applicationsResponse, interviewsResponse] =
          await Promise.all([
            api.get("/interviews/assigned-applications"),
            api.get("/interviews/my-interviews"),
          ]);

        if (!active) return;

        const foundApplication = applicationsResponse.data.find(
          (item) => String(item.id) === String(applicationId)
        );

        if (!foundApplication) {
          setApplication(null);
          setInterviews([]);
          setError("Application not found in your assigned applications.");
          return;
        }

        setApplication(foundApplication);

        setInterviews(
          interviewsResponse.data.filter(
            (item) => String(item.application_id) === String(applicationId)
          )
        );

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

    loadData();

    return () => {
      active = false;
    };
  }, [applicationId]);

  // Manual refresh
  const fetchData = async () => {
    try {
      setLoading(true);
      setError("");

      const [applicationsResponse, interviewsResponse] =
        await Promise.all([
          api.get("/interviews/assigned-applications"),
          api.get("/interviews/my-interviews"),
        ]);

      const foundApplication = applicationsResponse.data.find(
        (item) => String(item.id) === String(applicationId)
      );

      if (!foundApplication) {
        setApplication(null);
        setInterviews([]);
        setError("Application not found in your assigned applications.");
        return;
      }

      setApplication(foundApplication);

      setInterviews(
        interviewsResponse.data.filter(
          (item) => String(item.application_id) === String(applicationId)
        )
      );
    } catch (err) {
      setError(
        err.response?.data?.detail ||
          "Unable to load application details."
      );
    } finally {
      setLoading(false);
    }
  };

  const submitFeedback = async (event) => {
    event.preventDefault();

    try {
      setSubmitting(true);
      setError("");
      setSuccess("");

      await api.post(`/applications/${applicationId}/feedback`, {
        rating,
        comments: comments.trim(),
      });

      setSuccess("Interview feedback submitted successfully.");
      setComments("");
      setRating(5);
    } catch (err) {
      setError(
        err.response?.data?.detail ||
          "Unable to submit feedback."
      );
    } finally {
      setSubmitting(false);
    }
  };

  if (loading) {
    return (
      <main className="dashboard-main">
        <p className="dashboard-loading">
          Loading application details...
        </p>
      </main>
    );
  }

  return (
    <div className="dashboard-layout">
      <header className="dashboard-header">
        <div>
          <h1>Hiring Pipeline</h1>
          <p>Interviewer Portal</p>
        </div>

        <Link
          to="/interviewer/dashboard"
          className="view-details-button"
        >
          <ArrowLeft size={16} />
          Back to Dashboard
        </Link>
      </header>

      <main className="dashboard-main">
        <div className="dashboard-welcome">
          <div>
            <h2>Application Details</h2>
            <p>
              Review candidate information and submit your feedback.
            </p>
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
        {success && <div className="success-message">{success}</div>}

        {application && (
          <>
            <section className="dashboard-panel">
              <h3>
                <User size={19} />
                Candidate Information
              </h3>

              <div className="candidate-detail-grid">
                <div>
                  <span>Candidate Name</span>
                  <strong>{application.candidate_name}</strong>
                </div>

                <div>
                  <span>Email Address</span>
                  <strong>{application.candidate_email}</strong>
                </div>

                <div>
                  <span>Job ID</span>
                  <strong>{application.job_id}</strong>
                </div>

                <div>
                  <span>Application Source</span>
                  <strong>{application.source || "Not specified"}</strong>
                </div>

                <div>
                  <span>Current Stage</span>
                  <strong>{application.current_stage}</strong>
                </div>

                <div>
                  <span>Applied On</span>
                  <strong>
                    {new Date(application.applied_at).toLocaleDateString(
                      "en-IN"
                    )}
                  </strong>
                </div>
              </div>

              {application.notes && (
                <div className="candidate-notes">
                  <strong>Candidate Notes</strong>
                  <p>{application.notes}</p>
                </div>
              )}
            </section>

            <section className="dashboard-panel">
              <h3>
                <CalendarDays size={19} />
                Interview History
              </h3>

              {interviews.length === 0 ? (
                <p>No interviews found for this application.</p>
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
                          <CalendarDays size={14} />
                          {new Date(interview.scheduled_at).toLocaleString(
                            "en-IN"
                          )}
                        </p>

                        <p>
                          <Clock size={14} />
                          {interview.duration_minutes} minutes
                        </p>

                        <p>Status: {interview.status}</p>

                        {interview.meeting_link &&
                          interview.status === "SCHEDULED" && (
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

            <section className="dashboard-panel">
              <h3>
                <MessageSquare size={19} />
                Submit Interview Feedback
              </h3>

              <form
                className="feedback-form"
                onSubmit={submitFeedback}
              >
                <label htmlFor="rating">Candidate Rating</label>

                <select
                  id="rating"
                  value={rating}
                  onChange={(event) =>
                    setRating(Number(event.target.value))
                  }
                  required
                >
                  <option value={5}>5 - Excellent</option>
                  <option value={4}>4 - Very Good</option>
                  <option value={3}>3 - Good</option>
                  <option value={2}>2 - Average</option>
                  <option value={1}>1 - Poor</option>
                </select>

                <label htmlFor="comments">Feedback Comments</label>

                <textarea
                  id="comments"
                  rows={5}
                  minLength={1}
                  maxLength={5000}
                  value={comments}
                  onChange={(event) => setComments(event.target.value)}
                  placeholder="Enter your interview feedback..."
                  required
                />

                <button
                  type="submit"
                  className="primary-button"
                  disabled={submitting || !comments.trim()}
                >
                  <Send size={16} />
                  {submitting ? "Submitting..." : "Submit Feedback"}
                </button>
              </form>
            </section>
          </>
        )}
      </main>
    </div>
  );
}

export default InterviewerApplicationDetails;
