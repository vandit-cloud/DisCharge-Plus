import express from "express";
import cors from "cors";
import path from "path";
import { fileURLToPath } from "url";
import { eventTypes, venues } from "./data.js";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const app = express();
app.use(cors());
app.use(express.json());
app.use(express.static(path.join(__dirname, "public")));

const events = []; // bookings (kept in memory)

// Distance between two GPS points in km (Haversine formula)
function distanceKm(lat1, lng1, lat2, lng2) {
  const toRad = (deg) => (deg * Math.PI) / 180;
  const dLat = toRad(lat2 - lat1);
  const dLng = toRad(lng2 - lng1);
  const a = Math.sin(dLat / 2) ** 2 + Math.cos(toRad(lat1)) * Math.cos(toRad(lat2)) * Math.sin(dLng / 2) ** 2;
  return 6371 * 2 * Math.asin(Math.sqrt(a));
}

// GET /api/event-types
app.get("/api/event-types", (req, res) => res.json(eventTypes));

// GET /api/venues/suggest?type=birthday&guests=50&lat=23.03&lng=72.55&maxKm=25
app.get("/api/venues/suggest", (req, res) => {
  const preset = eventTypes[req.query.type];
  if (!preset) return res.status(400).json({ error: "type must be meeting, birthday or concert" });

  const guests = Number(req.query.guests) || preset.defaultGuests;
  const lat = Number(req.query.lat);
  const lng = Number(req.query.lng);
  const maxKm = Number(req.query.maxKm) || 30;
  if (Number.isNaN(lat) || Number.isNaN(lng)) return res.status(400).json({ error: "lat and lng are required" });

  const result = venues
    .filter((v) => v.capacity >= guests && v.capacity <= guests * 4) // right size for the crowd
    .filter((v) => preset.needs.every((need) => v.facilities.includes(need))) // has what the event needs
    .map((v) => ({ ...v, distanceKm: Number(distanceKm(lat, lng, v.lat, v.lng).toFixed(1)) }))
    .filter((v) => v.distanceKm <= maxKm)
    .sort((a, b) => a.distanceKm - b.distanceKm);

  res.json({ type: preset.label, guests, checklist: preset.checklist, venues: result });
});

// GET /api/events
app.get("/api/events", (req, res) => res.json(events));

// POST /api/events  { title, type, guests, date, venueId }
app.post("/api/events", (req, res) => {
  const { title, type, guests, date, venueId } = req.body;
  const venue = venues.find((v) => v.id === venueId);
  if (!title || !date || !eventTypes[type] || !venue) {
    return res.status(400).json({ error: "title, type, date and a valid venueId are required" });
  }
  if (events.some((e) => e.venueId === venueId && e.date === date)) {
    return res.status(409).json({ error: `${venue.name} is already booked on ${date}` });
  }
  const event = { id: events.length + 1, title, type, guests, date, venueId, venue: venue.name, city: venue.city };
  events.push(event);
  res.status(201).json(event);
});

// DELETE /api/events/:id
app.delete("/api/events/:id", (req, res) => {
  const index = events.findIndex((e) => e.id === Number(req.params.id));
  if (index === -1) return res.status(404).json({ error: "Event not found" });
  events.splice(index, 1);
  res.json({ message: "Event cancelled" });
});

const PORT = process.env.PORT || 3002;
app.listen(PORT, () => console.log(`Event API running at http://localhost:${PORT}`));
