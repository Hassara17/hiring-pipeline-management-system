
import { useEffect, useState } from "react";
import {
  Calendar,
  Clock,
  MapPin,
  Video,
  RefreshCw,
  XCircle,
  UserPlus,
  Users,
  Trash2,
  Pencil,
  Save,
  X,
} from "lucide-react";

import api from "../services/api";

function InterviewManagement({ applicationId }) {
  const [interviews, setInterviews] = useState([]);
  const [availableInterviewers, setAvailableInterviewers] = useState([]);
  const [assignedInterviewers, setAssignedInterviewers] = useState([]);
  const [selectedInterviewers, setSelectedInterviewers] = useState([]);

  const [loading, setLoading] = useState(true);
  const [assignmentLoading, setAssignmentLoading] = useState(false);
  const [saving, setSaving] = useState(false);
  const [updatingInterview, setUpdatingInterview] = useState(false);

  const [editingInterviewId, setEditingInterviewId] = useState(null);

  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  const initialFormData = {
    scheduled_at: "",
    duration_minutes: 60,
    interview_type: "TECHNICAL",
    location: "",
    meeting_link: "",
    notes: "",
  };

  const [formData, setFormData] = useState(initialFormData);
  const [editFormData, setEditFormData] = useState(initialFormData);

  const fetchInterviews = async () => {
    const response = await api.get(
      `/applications/${applicationId}/interviews`
    );

    setInterviews(response.data);
  };

  const fetchInterviewers = async () => {
    const [availableResponse, assignedResponse] = await Promise.all([
      api.get("/users/interviewers"),
      api.get(`/applications/${applicationId}/interviewers`),
    ]);

    setAvailableInterviewers(availableResponse.data);
    setAssignedInterviewers(assignedResponse.data);
  };

  const refreshData = async () => {
    try {
      setLoading(true);
      setError("");

      await Promise.all([
        fetchInterviews(),
        fetchInterviewers(),
      ]);
    } catch (err) {
      setError(
        err.response?.data?.detail ||
          "Unable to load interview information."
      );
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    let active = true;

    const loadData = async () => {
      try {
        const [interviewsResponse, availableResponse, assignedResponse] =
          await Promise.all([
            api.get(`/applications/${applicationId}/interviews`),
            api.get("/users/interviewers"),
            api.get(`/applications/${applicationId}/interviewers`),
          ]);

        if (!active) return;

        setInterviews(interviewsResponse.data);
        setAvailableInterviewers(availableResponse.data);
        setAssignedInterviewers(assignedResponse.data);
        setError("");
      } catch (err) {
        if (!active) return;

        setError(
          err.response?.data?.detail ||
            "Unable to load interview information."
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

  const handleChange = (event) => {
    setFormData({
      ...formData,
      [event.target.name]: event.target.value,
    });
  };

  const handleSchedule = async (event) => {
    event.preventDefault();

    try {
      setSaving(true);
      setError("");
      setSuccess("");

      const payload = {
        ...formData,
        scheduled_at: new Date(formData.scheduled_at).toISOString(),
        duration_minutes: Number(formData.duration_minutes),
        location: formData.location || null,
        meeting_link: formData.meeting_link || null,
        notes: formData.notes || null,
      };

      await api.post(
        `/applications/${applicationId}/interviews`,
        payload
      );

      setSuccess("Interview scheduled successfully.");
      setFormData(initialFormData);

      await fetchInterviews();
    } catch (err) {
      setError(
        err.response?.data?.detail ||
          "Unable to schedule interview."
      );
    } finally {
      setSaving(false);
    }
  };

  const handleInterviewerSelection = (interviewerId) => {
    setSelectedInterviewers((current) =>
      current.includes(interviewerId)
        ? current.filter((id) => id !== interviewerId)
        : [...current, interviewerId]
    );
  };

  const handleAssignInterviewers = async () => {
    if (selectedInterviewers.length === 0) {
      setError("Select at least one interviewer.");
      return;
    }

    try {
      setAssignmentLoading(true);
      setError("");
      setSuccess("");

      await api.post(
        `/applications/${applicationId}/interviewers`,
        {
          interviewer_ids: selectedInterviewers,
        }
      );

      setSelectedInterviewers([]);
      setSuccess("Interviewer(s) assigned successfully.");

      await fetchInterviewers();
    } catch (err) {
      setError(
        err.response?.data?.detail ||
          "Unable to assign interviewers."
      );
    } finally {
      setAssignmentLoading(false);
    }
  };

  const handleRemoveInterviewer = async (interviewerId) => {
    if (!window.confirm("Remove this interviewer assignment?")) {
      return;
    }

    try {
      setError("");
      setSuccess("");

      await api.delete(
        `/applications/${applicationId}/interviewers/${interviewerId}`
      );

      setSuccess("Interviewer removed successfully.");
      await fetchInterviewers();
    } catch (err) {
      setError(
        err.response?.data?.detail ||
          "Unable to remove interviewer."
      );
    }
  };

  const handleEditInterview = (interview) => {
    const localDate = new Date(interview.scheduled_at);

    const localDateTime = new Date(
      localDate.getTime() -
        localDate.getTimezoneOffset() * 60000
    )
      .toISOString()
      .slice(0, 16);

    setEditingInterviewId(interview.id);

    setEditFormData({
      scheduled_at: localDateTime,
      duration_minutes: interview.duration_minutes,
      interview_type: interview.interview_type,
      location: interview.location || "",
      meeting_link: interview.meeting_link || "",
      notes: interview.notes || "",
    });

    setError("");
    setSuccess("");
  };

  const handleEditChange = (event) => {
    setEditFormData({
      ...editFormData,
      [event.target.name]: event.target.value,
    });
  };

  const handleUpdateInterview = async (event) => {
    event.preventDefault();

    try {
      setUpdatingInterview(true);
      setError("");
      setSuccess("");

      const payload = {
        ...editFormData,
        scheduled_at: new Date(
          editFormData.scheduled_at
        ).toISOString(),
        duration_minutes: Number(editFormData.duration_minutes),
        location: editFormData.location || null,
        meeting_link: editFormData.meeting_link || null,
        notes: editFormData.notes || null,
      };

      await api.patch(
        `/applications/${applicationId}/interviews/${editingInterviewId}`,
        payload
      );

      setSuccess("Interview rescheduled successfully.");
      setEditingInterviewId(null);

      await fetchInterviews();
    } catch (err) {
      setError(
        err.response?.data?.detail ||
          "Unable to update interview."
      );
    } finally {
      setUpdatingInterview(false);
    }
  };

  const handleCancelEdit = () => {
    setEditingInterviewId(null);
    setEditFormData(initialFormData);
  };

  const handleCancel = async (interviewId) => {
    if (!window.confirm("Cancel this interview?")) {
      return;
    }

    try {
      setError("");
      setSuccess("");

      await api.patch(
        `/applications/${applicationId}/interviews/${interviewId}/cancel`
      );

      setSuccess("Interview cancelled successfully.");

      if (editingInterviewId === interviewId) {
        setEditingInterviewId(null);
      }

      await fetchInterviews();
    } catch (err) {
      setError(
        err.response?.data?.detail ||
          "Unable to cancel interview."
      );
    }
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

  const assignedIds = assignedInterviewers.map(
    (assignment) => assignment.interviewer_id
  );

  const unassignedInterviewers = availableInterviewers.filter(
    (interviewer) => !assignedIds.includes(interviewer.id)
  );

  return (
    <section className="details-card interview-management">
      <div className="interview-section-heading">
        <div>
          <h3>
            <Calendar size={20} />
            Interview Management
          </h3>
          <p>Schedule and manage candidate interviews.</p>
        </div>

        <button
          type="button"
          className="refresh-button"
          onClick={refreshData}
          disabled={loading}
        >
          <RefreshCw size={16} />
          Refresh
        </button>
      </div>

      {error && <div className="error-message">{error}</div>}
      {success && <div className="success-message">{success}</div>}

      <div className="interviewer-assignment-section">
        <h4>
          <Users size={18} />
          Interviewer Assignment
        </h4>

        <div className="assigned-interviewer-list">
          <h5>Assigned Interviewers</h5>

          {loading ? (
            <p>Loading interviewers...</p>
          ) : assignedInterviewers.length === 0 ? (
            <p>No interviewers assigned yet.</p>
          ) : (
            assignedInterviewers.map((assignment) => {
              const interviewer = availableInterviewers.find(
                (item) => item.id === assignment.interviewer_id
              );

              return (
                <div
                  className="assigned-interviewer"
                  key={assignment.id}
                >
                  <div>
                    <strong>
                      {interviewer?.full_name ||
                        `Interviewer #${assignment.interviewer_id}`}
                    </strong>
                    <span>{interviewer?.email || ""}</span>
                  </div>

                  <button
                    type="button"
                    className="remove-interviewer-button"
                    onClick={() =>
                      handleRemoveInterviewer(
                        assignment.interviewer_id
                      )
                    }
                    title="Remove interviewer"
                  >
                    <Trash2 size={16} />
                  </button>
                </div>
              );
            })
          )}
        </div>

        <div className="available-interviewer-list">
          <h5>Available Interviewers</h5>

          {loading ? (
            <p>Loading...</p>
          ) : unassignedInterviewers.length === 0 ? (
            <p>No additional active interviewers available.</p>
          ) : (
            unassignedInterviewers.map((interviewer) => (
              <label
                className="interviewer-option"
                key={interviewer.id}
              >
                <input
                  type="checkbox"
                  checked={selectedInterviewers.includes(interviewer.id)}
                  onChange={() =>
                    handleInterviewerSelection(interviewer.id)
                  }
                />

                <span>
                  <strong>{interviewer.full_name}</strong>
                  <small>{interviewer.email}</small>
                </span>
              </label>
            ))
          )}

          {unassignedInterviewers.length > 0 && (
            <button
              type="button"
              className="details-save-button"
              onClick={handleAssignInterviewers}
              disabled={
                assignmentLoading ||
                selectedInterviewers.length === 0
              }
            >
              <UserPlus size={16} />
              {assignmentLoading
                ? "Assigning..."
                : "Assign Selected Interviewers"}
            </button>
          )}
        </div>
      </div>

      <form className="interview-form" onSubmit={handleSchedule}>
        <h4>Schedule New Interview</h4>

        <div className="details-form-grid">
          <div>
            <label>Interview Date and Time</label>
            <input
              type="datetime-local"
              name="scheduled_at"
              value={formData.scheduled_at}
              onChange={handleChange}
              required
            />
          </div>

          <div>
            <label>Duration (Minutes)</label>
            <input
              type="number"
              name="duration_minutes"
              min="1"
              value={formData.duration_minutes}
              onChange={handleChange}
              required
            />
          </div>

          <div>
            <label>Interview Type</label>
            <select
              name="interview_type"
              value={formData.interview_type}
              onChange={handleChange}
              required
            >
              <option value="TECHNICAL">Technical</option>
              <option value="HR">HR</option>
              <option value="MANAGERIAL">Managerial</option>
              <option value="OTHER">Other</option>
            </select>
          </div>

          <div>
            <label>Location</label>
            <input
              name="location"
              value={formData.location}
              onChange={handleChange}
              placeholder="Office / Meeting room"
              maxLength={255}
            />
          </div>

          <div className="details-full-width">
            <label>Meeting Link</label>
            <input
              type="url"
              name="meeting_link"
              value={formData.meeting_link}
              onChange={handleChange}
              placeholder="https://..."
              maxLength={500}
            />
          </div>

          <div className="details-full-width">
            <label>Interview Notes</label>
            <textarea
              name="notes"
              value={formData.notes}
              onChange={handleChange}
              rows={3}
            />
          </div>
        </div>

        <button
          type="submit"
          className="details-save-button"
          disabled={saving}
        >
          <Calendar size={16} />
          {saving ? "Scheduling..." : "Schedule Interview"}
        </button>
      </form>

      <div className="interview-list">
        <h4>Scheduled Interviews</h4>

        {loading ? (
          <p className="applications-message">
            Loading interviews...
          </p>
        ) : interviews.length === 0 ? (
          <p className="applications-message">
            No interviews scheduled yet.
          </p>
        ) : (
          interviews.map((interview) => (
            <div className="interview-card" key={interview.id}>
              <div className="interview-card-heading">
                <div>
                  <h5>{interview.interview_type} Interview</h5>
                  <span
                    className={`interview-status ${interview.status.toLowerCase()}`}
                  >
                    {interview.status}
                  </span>
                </div>

                {interview.status === "SCHEDULED" && (
                  <div className="interview-action-buttons">
                    <button
                      type="button"
                      className="edit-interview-button"
                      onClick={() => handleEditInterview(interview)}
                      disabled={updatingInterview}
                    >
                      <Pencil size={15} />
                      Reschedule
                    </button>

                    <button
                      type="button"
                      className="reject-button"
                      onClick={() => handleCancel(interview.id)}
                    >
                      <XCircle size={15} />
                      Cancel
                    </button>
                  </div>
                )}
              </div>

              {editingInterviewId === interview.id && (
                <form
                  className="interview-edit-form"
                  onSubmit={handleUpdateInterview}
                >
                  <h5>Reschedule / Edit Interview</h5>

                  <div className="details-form-grid">
                    <div>
                      <label>Interview Date and Time</label>
                      <input
                        type="datetime-local"
                        name="scheduled_at"
                        value={editFormData.scheduled_at}
                        onChange={handleEditChange}
                        required
                      />
                    </div>

                    <div>
                      <label>Duration (Minutes)</label>
                      <input
                        type="number"
                        name="duration_minutes"
                        min="1"
                        value={editFormData.duration_minutes}
                        onChange={handleEditChange}
                        required
                      />
                    </div>

                    <div>
                      <label>Interview Type</label>
                      <select
                        name="interview_type"
                        value={editFormData.interview_type}
                        onChange={handleEditChange}
                        required
                      >
                        <option value="TECHNICAL">Technical</option>
                        <option value="HR">HR</option>
                        <option value="MANAGERIAL">Managerial</option>
                        <option value="OTHER">Other</option>
                      </select>
                    </div>

                    <div>
                      <label>Location</label>
                      <input
                        name="location"
                        value={editFormData.location}
                        onChange={handleEditChange}
                        placeholder="Office / Meeting room"
                        maxLength={255}
                      />
                    </div>

                    <div className="details-full-width">
                      <label>Meeting Link</label>
                      <input
                        type="url"
                        name="meeting_link"
                        value={editFormData.meeting_link}
                        onChange={handleEditChange}
                        placeholder="https://..."
                        maxLength={500}
                      />
                    </div>

                    <div className="details-full-width">
                      <label>Interview Notes</label>
                      <textarea
                        name="notes"
                        value={editFormData.notes}
                        onChange={handleEditChange}
                        rows={3}
                      />
                    </div>
                  </div>

                  <div className="interview-edit-actions">
                    <button
                      type="submit"
                      className="details-save-button"
                      disabled={updatingInterview}
                    >
                      <Save size={16} />
                      {updatingInterview
                        ? "Saving..."
                        : "Save Changes"}
                    </button>

                    <button
                      type="button"
                      className="refresh-button"
                      onClick={handleCancelEdit}
                      disabled={updatingInterview}
                    >
                      <X size={16} />
                      Cancel Editing
                    </button>
                  </div>
                </form>
              )}

              <div className="interview-information">
                <p>
                  <Calendar size={15} />
                  {formatDate(interview.scheduled_at)}
                </p>

                <p>
                  <Clock size={15} />
                  {interview.duration_minutes} minutes
                </p>

                {interview.location && (
                  <p>
                    <MapPin size={15} />
                    {interview.location}
                  </p>
                )}

                {interview.meeting_link && (
                  <p>
                    <Video size={15} />
                    <a
                      href={interview.meeting_link}
                      target="_blank"
                      rel="noreferrer"
                    >
                      Join Meeting
                    </a>
                  </p>
                )}
              </div>

              {interview.notes && (
                <p className="interview-notes">
                  {interview.notes}
                </p>
              )}
            </div>
          ))
        )}
      </div>
    </section>
  );
}

export default InterviewManagement;
