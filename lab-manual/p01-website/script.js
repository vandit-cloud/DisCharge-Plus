// Menu data: the page is built from this array, not hard-coded HTML
const menu = [
  { name: "Espresso", category: "coffee", price: 90 },
  { name: "Cappuccino", category: "coffee", price: 140 },
  { name: "Cold Coffee", category: "coffee", price: 160 },
  { name: "Veg Sandwich", category: "snacks", price: 120 },
  { name: "Chocolate Muffin", category: "snacks", price: 80 },
  { name: "Masala Fries", category: "snacks", price: 110 },
];

const grid = document.getElementById("menuGrid");

function showMenu(category) {
  const items = category === "all" ? menu : menu.filter((item) => item.category === category);
  grid.innerHTML = items
    .map((item) => `<div class="card"><h3>${item.name}</h3>
                    <p>${item.category}</p><p class="price">Rs. ${item.price}</p></div>`)
    .join("");
}

// Filter buttons
document.querySelectorAll(".filter").forEach((button) => {
  button.addEventListener("click", () => {
    document.querySelector(".filter.active").classList.remove("active");
    button.classList.add("active");
    showMenu(button.dataset.cat);
  });
});

// Dark mode toggle
const themeBtn = document.getElementById("themeBtn");
themeBtn.addEventListener("click", () => {
  document.body.classList.toggle("dark");
  themeBtn.textContent = document.body.classList.contains("dark") ? "Light" : "Dark";
});

// Contact form validation
document.getElementById("contactForm").addEventListener("submit", (event) => {
  event.preventDefault();
  const name = document.getElementById("name").value.trim();
  const email = document.getElementById("email").value.trim();
  const message = document.getElementById("message").value.trim();
  const msg = document.getElementById("formMsg");

  if (!name || !email || !message) {
    msg.textContent = "Please fill in all the fields.";
    msg.className = "error";
  } else if (!/^\S+@\S+\.\S+$/.test(email)) {
    msg.textContent = "Please enter a valid email address.";
    msg.className = "error";
  } else {
    msg.textContent = `Thank you, ${name}! We will reply soon.`;
    msg.className = "success";
    event.target.reset();
  }
});

showMenu("all");
