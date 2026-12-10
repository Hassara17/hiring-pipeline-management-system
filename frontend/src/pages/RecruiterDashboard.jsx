
import { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";

import {
  BriefcaseBusiness,
  Users,
  CalendarDays,
  UserCheck,
  LogOut,
  RefreshCw,
} from "lucide-react";

import {
  ResponsiveContainer,
  LineChart,
  Line,
  CartesianGrid,
  XAxis,
  YAxis,
  Tooltip,
} from "recharts";

import api from "../services/api";
import { useAuth } from "../context/useAuth";

function RecruiterDashboard() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const [dashboard, setDashboard] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const fetchDashboard = async () => {
    try {
      setLoading(true);
      setError("");

      const response = await api.get("/dashboard/");
      setDashboard(response.data);
    } catch (err) {
      setError(
        err.response?.data?.detail ||
          "Unable to load dashboard data."
      );
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    let active = true;

    const loadDashboard = async () => {
      try {
        const response = await api.get("/dashboard/");

        if (active) {
          setDashboard(response.data);
        }
      } catch (err) {
        if (active) {
          setError(
            err.response?.data?.detail ||
              "Unable to load dashboard data."
          );
        }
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

  const stats = [
    {
      label: "Open Positions",
      value: dashboard?.summary?.open_positions ?? 0,
      icon: BriefcaseBusiness,
      color: "blue",
    },
    {
      label: "Active Applications",
      value: dashboard?.summary?.active_applications ?? 0,
      icon: Users,
      color: "purple",
    },
    {
      label: "Interviews This Week",
      value: dashboard?.summary?.interviews_this_week ?? 0,
      icon: CalendarDays,
      color: "orange",
    },
    {
      label: "Hires This Month",
      value: dashboard?.summary?.hires_this_month ?? 0,
      icon: UserCheck,
      color: "green",
    },
  ];

  const jobStageData = dashboard?.job_stage_breakdown ?? [];
  const weeklyData = dashboard?.weekly_applications ?? [];

  // Total applications grouped by job opening
  const jobBreakdown = Object.values(
    jobStageData.reduce((result, item) => {
      if (!result[item.job_id]) {
        result[item.job_id] = {
          job_id: item.job_id,
          job_title: item.job_title,
          application_count: 0,
        };
      }

      result[item.job_id].application_count +=
        item.application_count;

      return result;
    }, {})
  );

  // Total applications grouped by stage
  const stageBreakdown = Object.values(
    jobStageData.reduce((result, item) => {
      if (!result[item.stage]) {
        result[item.stage] = {
          stage: item.stage,
          application_count: 0,
        };
      }

      result[item.stage].application_count +=
        item.application_count;

      return result;
    }, {})
  );

  const formatWeek = (value) => {
    if (!value) return "";

    return new Date(`${value}T00:00:00`).toLocaleDateString(
      "en-IN",
      {
        day: "numeric",
        month: "short",
      }
    );
  };

  return (
    <div className="dashboard-layout">
      <header className="dashboard-header">
        <div>
          <h1>Hiring Pipeline</h1>
          <p>Recruitment Management System</p>
        </div>

        <div className="header-user">
          <nav className="dashboard-nav">
            <Link to="/dashboard" className="nav-link active">
              Dashboard
            </Link>

            <Link to="/jobs" className="nav-link">
              <BriefcaseBusiness size={18} />
              Jobs
            </Link>

            <Link to="/applications" className="nav-link">
              <Users size={18} />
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

      <main className="dashboard-main">
        <div className="dashboard-welcome">
          <div>
            <h2>Recruiter Dashboard</h2>
            <p>
              Welcome back, {user?.full_name || "Recruiter"}.
              Here's your recruitment overview.
            </p>
          </div>

          <button
            className="refresh-button"
            onClick={fetchDashboard}
            disabled={loading}
          >
            <RefreshCw size={16} />
            Refresh
          </button>
        </div>

        {error && (
          <div className="error-message">{error}</div>
        )}

        {loading ? (
          <p className="dashboard-loading">
            Loading dashboard...
          </p>
        ) : (
          <>
            <section className="stats-grid">
              {stats.map((stat) => {
                const Icon = stat.icon;

                return (
                  <div className="stat-card" key={stat.label}>
                    <div className={`stat-icon ${stat.color}`}>
                      <Icon size={23} />
                    </div>

                    <div>
                      <p>{stat.label}</p>
                      <h3>{stat.value}</h3>
                    </div>
                  </div>
                );
              })}
            </section>

            <section className="dashboard-analytics-grid">
              <div className="dashboard-panel">
                <h3>Applications by Job Opening</h3>

                {jobBreakdown.length === 0 ? (
                  <p>No application data available.</p>
                ) : (
                  <div className="dashboard-breakdown-list">
                    {jobBreakdown.map((job) => (
                      <div
                        className="breakdown-item"
                        key={job.job_id}
                      >
                        <span>{job.job_title}</span>
                        <strong>{job.application_count}</strong>
                      </div>
                    ))}
                  </div>
                )}
              </div>

              <div className="dashboard-panel">
                <h3>Applications by Stage</h3>

                {stageBreakdown.length === 0 ? (
                  <p>No application data available.</p>
                ) : (
                  <div className="dashboard-breakdown-list">
                    {stageBreakdown.map((item) => (
                      <div
                        className="breakdown-item"
                        key={item.stage}
                      >
                        <span>{item.stage}</span>
                        <strong>{item.application_count}</strong>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            </section>

            <section className="dashboard-panel weekly-chart-panel">
              <h3>Weekly Applications</h3>
              <p>Applications received over the last 13 weeks.</p>

              {weeklyData.length === 0 ? (
                <p>No weekly application data available.</p>
              ) : (
                <div className="weekly-chart">
                  <ResponsiveContainer width="100%" height="100%">
                    <LineChart
                      data={weeklyData}
                      margin={{
                        top: 15,
                        right: 20,
                        left: 0,
                        bottom: 5,
                      }}
                    >
                      <CartesianGrid strokeDasharray="3 3" />

                      <XAxis
                        dataKey="week_start"
                        tickFormatter={formatWeek}
                        minTickGap={20}
                      />

                      <YAxis allowDecimals={false} />

                      <Tooltip
                        labelFormatter={(value) =>
                          `Week starting ${formatWeek(value)}`
                        }
                      />

                      <Line
                        type="monotone"
                        dataKey="application_count"
                        name="Applications"
                        stroke="#2563eb"
                        strokeWidth={3}
                        dot={{ r: 4 }}
                        activeDot={{ r: 6 }}
                      />
                    </LineChart>
                  </ResponsiveContainer>
                </div>
              )}
            </section>
          </>
        )}
      </main>
    </div>
  );
}

export default RecruiterDashboard;
