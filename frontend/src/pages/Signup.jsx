import { useState } from "react";
import axios from "axios";

function Signup() {
  const [form, setForm] = useState({
    name: "",
    email: "",
    password: ""
  });

  const handleSubmit = async (e) => {
    e.preventDefault();

    await axios.post("http://localhost:5001/auth/signup", form, {
      withCredentials: true
    });

    window.location.href = "/dashboard";
  };

  return (
    <div className="p-8">
      <h2 className="text-xl font-bold mb-4">Sign Up</h2>

      <form onSubmit={handleSubmit} className="space-y-4">
        <input
          placeholder="Name"
          onChange={(e) => setForm({...form, name: e.target.value})}
        />
        <input
          placeholder="Email"
          onChange={(e) => setForm({...form, email: e.target.value})}
        />
        <input
          type="password"
          placeholder="Password"
          onChange={(e) => setForm({...form, password: e.target.value})}
        />

        <button type="submit">Create Account</button>
      </form>
    </div>
  );
}

export default Signup;