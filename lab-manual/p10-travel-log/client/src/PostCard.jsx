import { useState } from "react";

// Pick a cover colour from the place name so every place keeps the same colour
const COLORS = ["#1abc9c", "#3498db", "#9b59b6", "#e67e22", "#e74c3c", "#16a085"];
const colorFor = (text) => COLORS[[...text].reduce((sum, ch) => sum + ch.charCodeAt(0), 0) % COLORS.length];

function PostCard({ post, onUpdate }) {
  const [comment, setComment] = useState({ name: "", text: "" });

  async function like() {
    const res = await fetch(`/api/posts/${post.id}/like`, { method: "POST" });
    onUpdate(await res.json());
  }

  async function addComment(e) {
    e.preventDefault();
    if (!comment.name || !comment.text) return;
    const res = await fetch(`/api/posts/${post.id}/comments`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(comment),
    });
    onUpdate(await res.json());
    setComment({ name: "", text: "" });
  }

  return (
    <article className="post">
      <div className="cover" style={{ background: colorFor(post.place) }}>{post.place}</div>
      <div className="body">
        <h3>{post.title}</h3>
        <p className="meta">
          by {post.author} {post.visitedOn && `· visited ${post.visitedOn}`} · {"★".repeat(post.rating)}
        </p>
        <p>{post.story}</p>
        <button className="like" onClick={like}>♥ {post.likes}</button>

        <div className="comments">
          {post.comments.map((c, i) => (
            <p key={i}><b>{c.name}:</b> {c.text}</p>
          ))}
          <form onSubmit={addComment}>
            <input placeholder="Name" value={comment.name} onChange={(e) => setComment({ ...comment, name: e.target.value })} />
            <input placeholder="Write a comment" value={comment.text} onChange={(e) => setComment({ ...comment, text: e.target.value })} />
            <button type="submit">Reply</button>
          </form>
        </div>
      </div>
    </article>
  );
}

export default PostCard;
