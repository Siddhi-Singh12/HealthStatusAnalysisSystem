import React, { useEffect, useState } from 'react';
import axios from 'axios';
import { useNavigate } from 'react-router-dom';

const BASE_URL = import.meta.env.VITE_BACKEND_URL;

const riskColors = {
  Low:    { bg: 'bg-green-100',  text: 'text-green-700',  border: 'border-green-300',  emoji: '✅' },
  Medium: { bg: 'bg-yellow-100', text: 'text-yellow-700', border: 'border-yellow-300', emoji: '⚠️' },
  High:   { bg: 'bg-red-100',    text: 'text-red-700',    border: 'border-red-300',    emoji: '🚨' },
};

function Dashboard() {

  const [data, setData] = useState(null);
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  // ✅ FIXED (inside component)
  const [rewards, setRewards] = useState(null);
  const [showAchievements, setShowAchievements] = useState(false);
  const [lastRewards, setLastRewards] = useState(null);

  const navigate = useNavigate();

  // ✅ Achievement popup logic
  useEffect(() => {
    const stored = localStorage.getItem('lastRewards');

    if (stored) {
      const parsed = JSON.parse(stored);

      if (parsed.achievements?.length > 0) {
        setLastRewards(parsed);
        setShowAchievements(true);
      }

      localStorage.removeItem('lastRewards');
    }
  }, []);

  // ✅ Fetch data
  useEffect(() => {
    const fetchData = async () => {
      try {
        const [userRes, healthRes] = await Promise.all([
          axios.get(`${BASE_URL}/auth/me`, { withCredentials: true }),
          axios.get(`${BASE_URL}/api/health/latest`, { withCredentials: true })
        ]);

        setUser(userRes.data.user);
        setData(healthRes.data.data);

      } catch (err) {
        console.error(err);
        navigate('/');
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, []);

  // 🔄 Loading
  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center text-indigo-600 text-xl font-medium">
        Loading your results...
      </div>
    );
  }

  const risk = data ? riskColors[data.riskLevel] : null;

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 py-8 px-4">
      <div className="max-w-2xl mx-auto space-y-6">

        {/* 🎉 Achievement Popup */}
        {showAchievements && lastRewards && (
          <div className="bg-gradient-to-r from-indigo-50 to-purple-50 border-2 border-indigo-200 rounded-2xl p-5">
            <div className="flex justify-between items-start mb-3">
              <h3 className="font-bold text-indigo-700 text-lg">
                🎉 +{lastRewards.pointsEarned} Points Earned!
              </h3>
              <button
                onClick={() => setShowAchievements(false)}
                className="text-gray-400 hover:text-gray-600 text-xl"
              >×</button>
            </div>

            {lastRewards.levelUp && (
              <div className="bg-indigo-600 text-white rounded-xl px-4 py-2 mb-3 text-center font-semibold">
                ⬆️ Level Up! You are now {lastRewards.level}!
              </div>
            )}

            <ul className="space-y-1">
              {lastRewards.achievements.map((a, i) => (
                <li key={i} className="text-sm text-indigo-800">{a}</li>
              ))}
            </ul>
          </div>
        )}

        {/* Header */}
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold text-indigo-700">💪 FlexCare</h1>
            {user && (
              <p className="text-gray-500 text-sm">
                Welcome, <span className="font-medium">{user.username || user.name}</span> 👋
              </p>
            )}
          </div>

          <button
            onClick={() => {
              window.location.href = `${BASE_URL}/auth/logout`;
            }}
            className="text-sm text-red-500 hover:underline"
          >
            Logout
          </button>
        </div>

        {/* No Data */}
        {!data ? (
          <div className="bg-white rounded-2xl shadow p-8 text-center">
            <p className="text-gray-500 mb-4">
              You haven't submitted a health assessment yet.
            </p>

            <button
              onClick={() => navigate('/form')}
              className="bg-indigo-600 text-white px-6 py-2 rounded-xl hover:bg-indigo-700 transition"
            >
              Take Assessment
            </button>
          </div>
        ) : (
          <>
            {/* Risk Card */}
            <div className={`${risk.bg} ${risk.border} border-2 rounded-2xl p-6 text-center shadow-sm`}>
              <div className="text-5xl mb-2">{risk.emoji}</div>

              <h2 className={`text-3xl font-bold ${risk.text}`}>
                {data.riskLevel} Risk
              </h2>

              <p className={`text-sm mt-1 ${risk.text}`}>
                Risk Score: {data.riskScore} points
              </p>

              <p className="text-gray-500 text-xs mt-2">
                Based on your latest assessment on{" "}
                {new Date(data.createdAt).toLocaleDateString()}
              </p>
            </div>

            {/* Alerts */}
            {data.alerts?.length > 0 && (
              <div className="bg-white rounded-2xl shadow p-5">
                <h3 className="font-semibold text-gray-700 mb-3">🔔 Health Alerts</h3>

                <ul className="space-y-2">
                  {data.alerts.map((alert, i) => (
                    <li
                      key={i}
                      className="text-sm bg-orange-50 text-orange-700 border border-orange-200 rounded-lg px-3 py-2"
                    >
                      {alert}
                    </li>
                  ))}
                </ul>
              </div>
            )}

            {/* Recommendations */}
            {data.recommendations?.length > 0 && (
              <div className="bg-white rounded-2xl shadow p-5">
                <h3 className="font-semibold text-gray-700 mb-3">💡 Recommendations</h3>

                <ul className="space-y-2">
                  {data.recommendations.map((rec, i) => (
                    <li
                      key={i}
                      className="text-sm bg-indigo-50 text-indigo-700 border border-indigo-200 rounded-lg px-3 py-2"
                    >
                      ✔ {rec}
                    </li>
                  ))}
                </ul>
              </div>
            )}

            {/* Stats */}
            <div className="bg-white rounded-2xl shadow p-5">
              <h3 className="font-semibold text-gray-700 mb-3">📊 Your Stats</h3>

              <div className="grid grid-cols-2 gap-3">
                {[
                  { label: 'Sleep',  value: `${data.sleepHours} hrs`,   icon: '😴' },
                  { label: 'Steps',  value: `${data.stepsPerDay}/day`,  icon: '🚶' },
                  { label: 'Stress', value: `${data.stressLevel}/10`,   icon: '🧠' },
                  { label: 'Diet',   value: data.dietType,              icon: '🥗' },
                ].map(stat => (
                  <div key={stat.label} className="bg-gray-50 rounded-xl px-4 py-3 flex items-center gap-3">
                    <span className="text-2xl">{stat.icon}</span>
                    <div>
                      <p className="text-xs text-gray-400">{stat.label}</p>
                      <p className="text-sm font-semibold text-gray-700 capitalize">
                        {stat.value}
                      </p>
                    </div>
                  </div>
                ))}
              </div>
            </div>

            {/* Retake */}
            <button
              onClick={() => navigate('/form')}
              className="w-full bg-indigo-600 hover:bg-indigo-700 text-white font-semibold py-3 rounded-xl transition-all shadow"
            >
              Retake Assessment
            </button>
          </>
        )}
      </div>
    </div>
  );
}

export default Dashboard;