// Dumpling Dash front end. Vanilla JS, no build step. -J

let menu = [];
const cart = {}; // item id -> quantity
let quoteRequestId = 0;

function money(amount) {
  return "$" + amount.toFixed(2);
}

function cartUnitPrice(item) {
  const tuesdaySpecial =
    new Date().getDay() === 2 && item.tags.includes("potsticker");
  return item.price - (tuesdaySpecial ? 2 : 0);
}

async function loadMenu() {
  const res = await fetch("/api/menu");
  menu = await res.json();
  renderMenu();
  renderCart();
}

function renderMenu() {
  const query = document.getElementById("search").value.trim().toLowerCase();
  const grid = document.getElementById("menu");
  grid.innerHTML = "";

  const visible = menu.filter(
    (item) =>
      item.name.toLowerCase().includes(query) ||
      item.description.toLowerCase().includes(query) ||
      item.tags.some((tag) => tag.toLowerCase().includes(query))
  );

  if (visible.length === 0) {
    grid.innerHTML = `<p class="muted">No dishes match “${query}”.</p>`;
    return;
  }

  for (const item of visible) {
    const card = document.createElement("article");
    const soldOut = item.available === false;
    card.className = "card" + (soldOut ? " sold-out" : "");
    card.innerHTML = `
      <div class="card-art" style="background:${item.color}">${item.emoji}</div>
      <div class="card-body">
        <h3>${item.name}</h3>
        <p>${item.description}</p>
        <div class="tags">${item.tags.map((t) => `<span class="tag">${t}</span>`).join("")}</div>
        <div class="card-foot">
          <span class="price">${money(item.price)}</span>
          ${soldOut ? '<span class="badge">Sold out</span>' : ""}
          <button class="btn add" data-id="${item.id}" ${soldOut ? "disabled" : ""}>Add</button>
        </div>
      </div>`;
    grid.appendChild(card);
  }
}

function addToCart(id) {
  cart[id] = (cart[id] || 0) + 1;
  renderCart();
}

function setQuantity(id, value) {
  const qty = Number(value);
  if (!Number.isInteger(qty) || qty < 1 || qty > 50) return renderCart();
  cart[id] = qty;
  renderCart();
}

function showTotals(quote) {
  document.getElementById("subtotal").textContent = money(quote.subtotal);
  document.getElementById("discount").textContent = "−" + money(quote.discount);
  document.getElementById("tax").textContent = money(quote.tax);
  document.getElementById("total").textContent = money(quote.total);
}

async function updateQuote(lines) {
  const requestId = ++quoteRequestId;
  const checkoutButton = document.getElementById("checkout");
  const error = document.getElementById("error");
  checkoutButton.disabled = true;
  error.textContent = "";

  if (lines.length === 0) {
    showTotals({ subtotal: 0, discount: 0, tax: 0, total: 0 });
    return;
  }

  try {
    const res = await fetch("/api/quote", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ lines }),
    });
    const quote = await res.json();
    if (!res.ok) throw new Error(quote.error || "Could not calculate your order.");
    if (requestId !== quoteRequestId) return;

    showTotals(quote);
    checkoutButton.disabled = false;
  } catch (err) {
    if (requestId !== quoteRequestId) return;
    error.textContent = err.message || "Could not calculate your order. Please try again.";
  }
}

function renderCart() {
  const list = document.getElementById("cart-lines");
  list.innerHTML = "";
  const ids = Object.keys(cart);
  document.getElementById("cart-empty").hidden = ids.length > 0;

  for (const id of ids) {
    const item = menu.find((m) => m.id === id);
    const li = document.createElement("li");
    li.innerHTML = `
      <span class="line-name">${item.name}</span>
      <input class="qty" type="number" min="1" max="50" step="1" value="${cart[id]}" data-id="${id}" aria-label="Quantity of ${item.name}">
      <span class="line-price">${money(cartUnitPrice(item) * cart[id])}</span>
      <button class="remove" data-id="${id}" aria-label="Remove ${item.name}">×</button>`;
    list.appendChild(li);
  }

  const lines = ids.map((id) => ({ id, qty: cart[id] }));
  updateQuote(lines);
}

async function checkout() {
  const error = document.getElementById("error");
  error.textContent = "";

  const lines = Object.entries(cart).map(([id, qty]) => ({ id, qty }));
  if (lines.length === 0) {
    error.textContent = "Your order is empty.";
    return;
  }

  const res = await fetch("/api/orders", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      customer: document.getElementById("customer").value.trim() || "Guest",
      lines,
    }),
  });
  const data = await res.json();

  if (!res.ok) {
    error.textContent = data.error || "Something went wrong.";
    return;
  }
  window.location.href = `confirm.html?id=${data.id}`;
}

document.getElementById("search").addEventListener("input", renderMenu);

document.getElementById("menu").addEventListener("click", (e) => {
  const btn = e.target.closest("button.add");
  if (btn && !btn.disabled) addToCart(btn.dataset.id);
});

document.getElementById("cart-lines").addEventListener("change", (e) => {
  if (e.target.classList.contains("qty")) setQuantity(e.target.dataset.id, e.target.value);
});

document.getElementById("cart-lines").addEventListener("click", (e) => {
  if (e.target.classList.contains("remove")) {
    delete cart[e.target.dataset.id];
    renderCart();
  }
});

document.getElementById("checkout").addEventListener("click", checkout);

if (new Date().getDay() === 2) {
  document.getElementById("tuesday").hidden = false;
}

loadMenu();
