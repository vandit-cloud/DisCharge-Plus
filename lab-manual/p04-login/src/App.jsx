import { useState } from "react";

// Demo user. In a real app the server would check the password.
const DEMO_USER = { email: "student@ait.ac.in", password: "React@123" };

function App() {
  const [form, setForm] = useState({ email: "", password: "", remember: false });
  const [errors, setErrors] = useState({});
  const [showPassword, setShowPassword] = useState(false);
  const [loggedInUser, setLoggedInUser] = useState(null);
  const [loginError, setLoginError] = useState("");

  function handleChange(e) {
    const { name, value, type, checked } = e.target;
    setForm({ ...form, [name]: type === "checkbox" ? checked : value });
    setLoginError("");
  }

  function validate() {
    const newErrors = {};
    if (!form.email) newErrors.email = "Email is required";
    else if (!/^\S+@\S+\.\S+$/.test(form.email)) newErrors.email = "Enter a valid email";
    if (!form.password) newErrors.password = "Password is required";
    else if (form.password.length < 6) newErrors.password = "Password must be at least 6 characters";
    return newErrors;
  }

  function handleSubmit(e) {
    e.preventDefault();
    const newErrors = validate();
    setErrors(newErrors);
    setLoginError("");
    if (Object.keys(newErrors).length > 0) return;

    if (form.email === DEMO_USER.email && form.password === DEMO_USER.password) {
      setLoggedInUser(form.email);
    } else {
      setLoginError("Invalid email or password");
    }
  }

  function logout() {
    setLoggedInUser(null);
    setForm({ email: "", password: "", remember: false });
  }

  if (loggedInUser) {
    return (
      <div className="card">
        <h2>Welcome!</h2>
        <p>You are logged in as <b>{loggedInUser}</b></p>
        <button onClick={logout}>Logout</button>
      </div>
    );
  }

  return (
    <form className="card" onSubmit={handleSubmit} noValidate>
      <h2>Login</h2>

      <label>Email</label>
      <input name="email" type="email" value={form.email} onChange={handleChange} placeholder="you@example.com" />
      {errors.email && <p className="error">{errors.email}</p>}

      <label>Password</label>
      <div className="password-row">
        <input
          name="password"
          type={showPassword ? "text" : "password"}
          value={form.password}
          onChange={handleChange}
          placeholder="Enter password"
        />
        <button type="button" className="link" onClick={() => setShowPassword(!showPassword)}>
          {showPassword ? "Hide" : "Show"}
        </button>
      </div>
      {errors.password && <p className="error">{errors.password}</p>}

      <label className="remember">
        <input name="remember" type="checkbox" checked={form.remember} onChange={handleChange} /> Remember me
      </label>

      {loginError && <p className="error center">{loginError}</p>}
      <button type="submit">Login</button>
    </form>
  );
}

export default App;
