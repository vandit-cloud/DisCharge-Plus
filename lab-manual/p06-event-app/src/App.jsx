import { useState } from "react";
import { eventTypes, suggestVenues } from "./venues.js";

function App() {
  const [form, setForm] = useState({ title: "", type: "birthday", guests: 50, budget: "", date: "" });
  const [suggestions, setSuggestions] = useState(null);
  const [events, setEvents] = useState([]);

  const handleChange = (e) => setForm({ ...form, [e.target.name]: e.target.value });

  function findVenues(e) {
    e.preventDefault();
    setSuggestions(suggestVenues(form.type, Number(form.guests), Number(form.budget)));
  }

  function bookVenue(venue) {
    if (!form.title || !form.date) return alert("Please enter the event name and date first.");
    setEvents([...events, { ...form, id: Date.now(), venue: venue.name }]);
    setSuggestions(null);
    setForm({ ...form, title: "", date: "" });
  }

  const removeEvent = (id) => setEvents(events.filter((ev) => ev.id !== id));

  return (
    <div className="page">
      <h1>Event Planner</h1>

      <form className="panel" onSubmit={findVenues}>
        <input name="title" placeholder="Event name" value={form.title} onChange={handleChange} />
        <select name="type" value={form.type} onChange={handleChange}>
          {Object.entries(eventTypes).map(([key, label]) => (
            <option key={key} value={key}>{label}</option>
          ))}
        </select>
        <input name="guests" type="number" min="1" placeholder="Guests" value={form.guests} onChange={handleChange} />
        <input name="budget" type="number" placeholder="Max budget (Rs.)" value={form.budget} onChange={handleChange} />
        <input name="date" type="date" value={form.date} onChange={handleChange} />
        <button type="submit">Suggest Venues</button>
      </form>

      {suggestions && (
        <section>
          <h2>Suggested venues for {form.guests} guests</h2>
          {suggestions.length === 0 && <p className="empty">No venue matches. Try changing the crowd size or budget.</p>}
          <div className="grid">
            {suggestions.map((v) => (
              <div key={v.id} className="card">
                <h3>{v.name}</h3>
                <p>{v.area} &middot; up to {v.capacity} people</p>
                <p>Rs. {v.pricePerDay.toLocaleString("en-IN")} / day</p>
                <div className="bar"><span style={{ width: `${v.fit}%` }} /></div>
                <small>{v.fit}% of seats filled</small>
                <button onClick={() => bookVenue(v)}>Book</button>
              </div>
            ))}
          </div>
        </section>
      )}

      <section>
        <h2>My Events ({events.length})</h2>
        {events.length === 0 ? (
          <p className="empty">No events planned yet.</p>
        ) : (
          <table>
            <thead>
              <tr><th>Event</th><th>Type</th><th>Date</th><th>Guests</th><th>Venue</th><th></th></tr>
            </thead>
            <tbody>
              {events.map((ev) => (
                <tr key={ev.id}>
                  <td>{ev.title}</td><td>{eventTypes[ev.type]}</td><td>{ev.date}</td>
                  <td>{ev.guests}</td><td>{ev.venue}</td>
                  <td><button className="danger" onClick={() => removeEvent(ev.id)}>Cancel</button></td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </section>
    </div>
  );
}

export default App;
