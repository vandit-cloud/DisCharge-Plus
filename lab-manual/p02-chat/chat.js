const contacts = ["Aarav", "Diya", "Kabir", "Meera"];
const autoReplies = ["Okay!", "Sounds good.", "I will call you later.", "Haha, nice one!", "See you tomorrow."];

// All conversations are kept in localStorage so they survive a page refresh
let chats = JSON.parse(localStorage.getItem("chats")) || {};
let unread = {};
let current = null;

const contactList = document.getElementById("contactList");
const messagesBox = document.getElementById("messages");
const statusText = document.getElementById("status");

function save() {
  localStorage.setItem("chats", JSON.stringify(chats));
}

function timeNow() {
  return new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
}

function renderContacts(filter = "") {
  contactList.innerHTML = "";
  contacts
    .filter((name) => name.toLowerCase().includes(filter.toLowerCase()))
    .forEach((name) => {
      const li = document.createElement("li");
      li.className = name === current ? "active" : "";
      li.innerHTML = `<span>${name}</span>` + (unread[name] ? `<span class="unread">${unread[name]}</span>` : "");
      li.onclick = () => openChat(name);
      contactList.appendChild(li);
    });
}

function renderMessages() {
  messagesBox.innerHTML = "";
  (chats[current] || []).forEach((m) => {
    const div = document.createElement("div");
    div.className = `msg ${m.from === "me" ? "sent" : "received"}`;
    div.innerHTML = `${m.text}<span class="time">${m.time}</span>`;
    messagesBox.appendChild(div);
  });
  messagesBox.scrollTop = messagesBox.scrollHeight;
}

function openChat(name) {
  current = name;
  unread[name] = 0;
  document.getElementById("chatName").textContent = name;
  statusText.textContent = "online";
  renderContacts(document.getElementById("search").value);
  renderMessages();
}

function addMessage(name, from, text) {
  chats[name] = chats[name] || [];
  chats[name].push({ from, text, time: timeNow() });
  save();
  if (name === current) renderMessages();
  else { unread[name] = (unread[name] || 0) + 1; renderContacts(); }
}

document.getElementById("sendForm").addEventListener("submit", (e) => {
  e.preventDefault();
  const input = document.getElementById("messageInput");
  const text = input.value.trim();
  if (!text || !current) return;

  addMessage(current, "me", text);
  input.value = "";

  // Simulate the other person typing and replying
  const name = current;
  statusText.textContent = "typing...";
  setTimeout(() => {
    const reply = autoReplies[Math.floor(Math.random() * autoReplies.length)];
    addMessage(name, name, reply);
    if (name === current) statusText.textContent = "online";
  }, 1200);
});

document.getElementById("search").addEventListener("input", (e) => renderContacts(e.target.value));

renderContacts();
