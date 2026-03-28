import { useState } from "react";
import axios from "axios";
import { useNavigate } from "react-router-dom";

function HealthForm() {
  const navigate = useNavigate();
  const [loading, setLoading] = useState(false);
  const [formData, setFormData] = useState({
    age: "",
    weight: "",
    height: "",
    sleepHours: "",
    stepsPerDay: "",
    stressLevel: 5,
    dietType: "moderate",
    smokingStatus: false,
    alcoholUse: false,
  });

  const handleChange = (e) => {
    const { name, value, type, checked } = e.target;
    setFormData((prev) => ({
      ...prev,
      [name]: type === "checkbox" ? checked : value,
    }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    try {
      const BASE_URL = import.meta.env.VITE_BACKEND_URL;

      const response = await axios.post(
        `${BASE_URL}/api/health/submit`,
        formData,
        { withCredentials: true }
      );

      // ── Rewards temporarily save karo dashboard ke liye ──
      if (response.data.rewards) {
        localStorage.setItem(
          "lastRewards",
          JSON.stringify(response.data.rewards)
        );
      }

      navigate("/dashboard");
    } catch (err) {
      alert("Error submitting form. Please log in first.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gray-50 py-10 px-4">
      <div className="max-w-xl mx-auto bg-white rounded-2xl shadow-md p-8">
        <h2 className="text-2xl font-bold text-indigo-700 mb-1">
          Health Assessment
        </h2>
        <p className="text-gray-500 text-sm mb-6">
          Fill in your daily lifestyle details
        </p>

        <form onSubmit={handleSubmit} className="space-y-5">
          {/* Age, Weight, Height */}
          <div className="grid grid-cols-3 gap-3">
            {["age", "weight", "height"].map((field) => (
              <div key={field}>
                <label className="block text-sm font-medium text-gray-700 capitalize mb-1">
                  {field}{" "}
                  {field === "weight"
                    ? "(kg)"
                    : field === "height"
                      ? "(cm)"
                      : "(yrs)"}
                </label>
                <input
                  type="number"
                  name={field}
                  value={formData[field]}
                  onChange={handleChange}
                  required
                  className="w-full border rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-400"
                />
              </div>
            ))}
          </div>

          {/* Sleep Hours */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Sleep Hours per night
            </label>
            <input
              type="number"
              name="sleepHours"
              value={formData.sleepHours}
              onChange={handleChange}
              required
              min="1"
              max="24"
              className="w-full border rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-400"
            />
          </div>

          {/* Steps per Day */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Steps per Day
            </label>
            <input
              type="number"
              name="stepsPerDay"
              value={formData.stepsPerDay}
              onChange={handleChange}
              required
              className="w-full border rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-400"
            />
          </div>

          {/* Stress Level Slider */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Stress Level:{" "}
              <span className="text-indigo-600 font-bold">
                {formData.stressLevel}
              </span>{" "}
              / 10
            </label>
            <input
              type="range"
              name="stressLevel"
              min="1"
              max="10"
              value={formData.stressLevel}
              onChange={handleChange}
              className="w-full accent-indigo-600"
            />
            <div className="flex justify-between text-xs text-gray-400 mt-1">
              <span>Very Low</span>
              <span>Very High</span>
            </div>
          </div>

          {/* Diet Type */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Diet Type
            </label>
            <select
              name="dietType"
              value={formData.dietType}
              onChange={handleChange}
              className="w-full border rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-400"
            >
              <option value="healthy">
                🥗 Healthy (lots of veggies, fruits, whole grains)
              </option>
              <option value="moderate">🍱 Moderate (mixed diet)</option>
              <option value="unhealthy">
                🍔 Unhealthy (fast food, processed food)
              </option>
            </select>
          </div>

          {/* Smoking & Alcohol */}
          <div className="flex gap-6">
            <label className="flex items-center gap-2 cursor-pointer">
              <input
                type="checkbox"
                name="smokingStatus"
                checked={formData.smokingStatus}
                onChange={handleChange}
                className="w-4 h-4 accent-indigo-600"
              />
              <span className="text-sm text-gray-700">🚬 I smoke</span>
            </label>
            <label className="flex items-center gap-2 cursor-pointer">
              <input
                type="checkbox"
                name="alcoholUse"
                checked={formData.alcoholUse}
                onChange={handleChange}
                className="w-4 h-4 accent-indigo-600"
              />
              <span className="text-sm text-gray-700">🍺 I drink alcohol</span>
            </label>
          </div>

          {/* Submit */}
          <button
            type="submit"
            disabled={loading}
            className="w-full bg-indigo-600 hover:bg-indigo-700 text-white font-semibold py-3 rounded-xl transition-all disabled:opacity-60"
          >
            {loading ? "Analyzing..." : "Analyze My Health 🔍"}
          </button>
        </form>
      </div>
    </div>
  );
}

export default HealthForm;