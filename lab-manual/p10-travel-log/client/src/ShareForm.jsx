import { useState } from "react";

const EMPTY = { title: "", place: "", author: "", visitedOn: "", rating: 5, story: "" };

function ShareForm({ onShared }) {
  const [form, setForm] = useState(EMPTY);
  const [error, setError] = useState("");

  const handleChange = (e) => setForm({ ...form, [e.target.name]: e.target.value });

  async function handleSubmit(e) {
    e.preventDefault();
    const res = await fetch("/api/posts", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(form),
    });
    const data = await res.json();
    if (!res.ok) return setError(data.error);
    setForm(EMPTY);
    onShared(data);
  }

  return (
    <form className="share-form" onSubmit={handleSubmit}>
      <h2>Share your travel experience</h2>
      <div className="row">
        <input name="title" placeholder="Title" value={form.title} onChange={handleChange} />
        <input name="place" placeholder="Place" value={form.place} onChange={handleChange} />
      </div>
      <div className="row">
        <input name="author" placeholder="Your name" value={form.author} onChange={handleChange} />
        <input name="visitedOn" type="month" value={form.visitedOn} onChange={handleChange} />
        <select name="rating" value={form.rating} onChange={handleChange}>
          {[5, 4, 3, 2, 1].map((n) => <option key={n} value={n}>{"★".repeat(n)}</option>)}
        </select>
      </div>
      <textarea name="story" rows="4" placeholder="Tell us about your trip..." value={form.story} onChange={handleChange} />
      {error && <p className="error">{error}</p>}
      <button type="submit">Post</button>
    </form>
  );
}

export default ShareForm;
