import { useEffect, useState } from "react";
import ShareForm from "./ShareForm.jsx";
import PostCard from "./PostCard.jsx";

function App() {
  const [posts, setPosts] = useState([]);
  const [search, setSearch] = useState("");
  const [showForm, setShowForm] = useState(false);

  async function loadPosts() {
    const res = await fetch(`/api/posts?search=${encodeURIComponent(search)}`);
    setPosts(await res.json());
  }

  // Reload whenever the search text changes
  useEffect(() => {
    loadPosts();
  }, [search]);

  // Replace one post in the list after a like or comment
  const updatePost = (updated) => setPosts(posts.map((p) => (p.id === updated.id ? updated : p)));

  return (
    <div className="app">
      <header>
        <h1>Travel Log</h1>
        <input placeholder="Search places or stories..." value={search} onChange={(e) => setSearch(e.target.value)} />
        <button onClick={() => setShowForm(!showForm)}>{showForm ? "Close" : "+ Share Experience"}</button>
      </header>

      {showForm && (
        <ShareForm
          onShared={() => {
            setShowForm(false);
            loadPosts();
          }}
        />
      )}

      <div className="posts">
        {posts.map((post) => <PostCard key={post.id} post={post} onUpdate={updatePost} />)}
        {posts.length === 0 && <p className="empty">No travel stories found.</p>}
      </div>
    </div>
  );
}

export default App;
