import express from "express";
import fs from "fs";
import path from "path";
import { fileURLToPath } from "url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const DATA_FILE = path.join(__dirname, "posts.json");
const app = express();
app.use(express.json());
app.use(express.static(path.join(__dirname, "client", "dist"))); // the built React app

// Posts are saved in a JSON file so they are not lost when the server restarts
const readPosts = () => (fs.existsSync(DATA_FILE) ? JSON.parse(fs.readFileSync(DATA_FILE, "utf8")) : []);
const writePosts = (posts) => fs.writeFileSync(DATA_FILE, JSON.stringify(posts, null, 2));

// GET /api/posts?search=goa -> newest first
app.get("/api/posts", (req, res) => {
  const search = (req.query.search || "").toLowerCase();
  const posts = readPosts()
    .filter((p) => [p.title, p.place, p.story].join(" ").toLowerCase().includes(search))
    .sort((a, b) => b.createdAt.localeCompare(a.createdAt));
  res.json(posts);
});

// POST /api/posts -> share a new travel experience
app.post("/api/posts", (req, res) => {
  const { title, place, author, visitedOn, rating, story } = req.body;
  if (!title || !place || !author || !story) {
    return res.status(400).json({ error: "title, place, author and story are required" });
  }
  const posts = readPosts();
  const post = {
    id: Date.now(),
    title, place, author, visitedOn,
    rating: Math.min(5, Math.max(1, Number(rating) || 5)),
    story,
    likes: 0,
    comments: [],
    createdAt: new Date().toISOString(),
  };
  posts.push(post);
  writePosts(posts);
  res.status(201).json(post);
});

// POST /api/posts/:id/like
app.post("/api/posts/:id/like", (req, res) => {
  const posts = readPosts();
  const post = posts.find((p) => p.id === Number(req.params.id));
  if (!post) return res.status(404).json({ error: "Post not found" });
  post.likes++;
  writePosts(posts);
  res.json(post);
});

// POST /api/posts/:id/comments  { name, text }
app.post("/api/posts/:id/comments", (req, res) => {
  const { name, text } = req.body;
  if (!name || !text) return res.status(400).json({ error: "name and text are required" });
  const posts = readPosts();
  const post = posts.find((p) => p.id === Number(req.params.id));
  if (!post) return res.status(404).json({ error: "Post not found" });
  post.comments.push({ name, text });
  writePosts(posts);
  res.status(201).json(post);
});

const PORT = process.env.PORT || 3003;
app.listen(PORT, () => console.log(`Travel Log running at http://localhost:${PORT}`));
