const API_BASE = "http://localhost:8000/api";

let authToken = null;
let currentDish = null;
let currentLocation = null;
let priceChart = null;

function setAuthToken(token) {
  authToken = token;
}

async function apiRequest(path, method = "GET", body = null) {
  const headers = { "Content-Type": "application/json" };
  if (authToken) {
    headers["Authorization"] = `Bearer ${authToken}`;
  }
  const res = await fetch(`${API_BASE}${path}`, {
    method,
    headers,
    body: body ? JSON.stringify(body) : null,
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    throw new Error(data.detail || "Request failed");
  }
  return data;
}

// ===== Auth page logic (auth.html) =====
window.addEventListener("DOMContentLoaded", () => {
  // localStorage से token restore करो
  const stored = window.localStorage.getItem("fpai_token");
  if (stored) {
    authToken = stored;
  }

  const loginTab = document.getElementById("login-tab");
  const signupTab = document.getElementById("signup-tab");
  const loginForm = document.getElementById("login-form");
  const signupForm = document.getElementById("signup-form");

  if (loginTab && signupTab && loginForm && signupForm) {
    loginTab.addEventListener("click", () => {
      loginTab.classList.add("active");
      signupTab.classList.remove("active");
      loginForm.classList.remove("hidden");
      signupForm.classList.add("hidden");
    });

    signupTab.addEventListener("click", () => {
      signupTab.classList.add("active");
      loginTab.classList.remove("active");
      signupForm.classList.remove("hidden");
      loginForm.classList.add("hidden");
    });

    loginForm.addEventListener("submit", async (e) => {
      e.preventDefault();
      const email = document.getElementById("login-email").value;
      const password = document.getElementById("login-password").value;
      const msg = document.getElementById("auth-message");
      msg.textContent = "Logging in...";
      msg.classList.remove("error");
      try {
        const data = await apiRequest("/login/", "POST", { email, password });
        setAuthToken(data.token);
        window.localStorage.setItem("fpai_token", data.token);
        msg.textContent = "Login success.";
      } catch (err) {
        msg.textContent = err.message;
        msg.classList.add("error");
      }
    });

    signupForm.addEventListener("submit", async (e) => {
      e.preventDefault();
      const name = document.getElementById("signup-name").value;
      const email = document.getElementById("signup-email").value;
      const password = document.getElementById("signup-password").value;
      const msg = document.getElementById("auth-message");
      msg.textContent = "Creating account...";
      msg.classList.remove("error");
      try {
        const data = await apiRequest("/signup/", "POST", {
          name,
          email,
          password,
        });
        setAuthToken(data.token);
        window.localStorage.setItem("fpai_token", data.token);
        msg.textContent = "Signup success.";
      } catch (err) {
        msg.textContent = err.message;
        msg.classList.add("error");
      }
    });
  }

  // ===== Home page logic (index.html) =====
  const exploreBtn = document.getElementById("explore-btn");
  const locationInput = document.getElementById("location-input");
  if (exploreBtn && locationInput) {
    exploreBtn.addEventListener("click", async () => {
      const location = locationInput.value.trim();
      const msg = document.getElementById("home-message");
      if (!location) {
        msg.textContent = "कृपया location दर्ज करें।";
        msg.classList.add("error");
        return;
      }
      msg.textContent = "Popular dishes के लिए Zomato/Swiggy prices ला रहे हैं...";
      msg.classList.remove("error");
      currentLocation = location;
      try {
        const res = await apiRequest("/home-dishes/", "POST", { location });
        renderHomeCards(res.items, location);
        msg.textContent = "";
      } catch (err) {
        msg.textContent = err.message;
        msg.classList.add("error");
      }
    });
  }

  // Cart हमेशा load हो
  loadCart();

  // Modal close handler
  const modalClose = document.getElementById("modal-close");
  if (modalClose) {
    modalClose.addEventListener("click", () => {
      document.getElementById("analysis-modal").classList.add("hidden");
    });
  }
});

// ===== Home cards rendering =====
function renderHomeCards(items, location) {
  const grid = document.getElementById("cards-grid");
  if (!grid) return;
  grid.innerHTML = "";

  items.forEach((item) => {
    const zomato = item.platforms.find((p) => p.name === "Zomato");
    const swiggy = item.platforms.find((p) => p.name === "Swiggy");
    const cheapest = item.cheapest_platform;

    const card = document.createElement("div");
    card.className = "card-sub";
    card.innerHTML = `
      <h3>${item.dish}</h3>
      <p class="message">${item.location} • Best now: <strong>${cheapest}</strong></p>
      <table>
        <thead>
          <tr>
            <th>Platform</th>
            <th>Total</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td>Zomato</td>
            <td>₹${zomato.total_price}</td>
          </tr>
          <tr>
            <td>Swiggy</td>
            <td>₹${swiggy.total_price}</td>
          </tr>
        </tbody>
      </table>
      <div class="search-row" style="margin-top:0.6rem;">
        <button class="add-btn">🛒 Add to cart</button>
      </div>
    `;

    const addBtn = card.querySelector(".add-btn");

    addBtn.addEventListener("click", async () => {
      if (!authToken) {
        window.location.href = "auth.html?next=index.html";
        return;
      }
      currentDish = item.dish;
      currentLocation = location;
      // cheapest platform object
      const platform =
        item.platforms.find((p) => p.name === item.cheapest_platform) ||
        item.platforms[0];
      await addToCartPlatform(item.dish, location, platform);
    });

    grid.appendChild(card);
  });
}

async function loadAnalysis(dish, location) {
  const modal = document.getElementById("analysis-modal");
  const title = document.getElementById("modal-title");
  const msg = document.getElementById("prediction-summary");
  const recoList = document.getElementById("recommendations-list");
  title.textContent = `Analysis – ${dish}`;
  msg.textContent = "लोड हो रहा है...";
  recoList.innerHTML = "";
  modal.classList.remove("hidden");

  try {
    const prediction = await apiRequest("/predict-price/", "POST", {
      dish,
      location,
    });
    renderPrediction(prediction);
    const recos = await apiRequest("/recommendations/", "POST", {
      dish,
      location,
    });
    renderRecommendations(recos);
  } catch (err) {
    msg.textContent = err.message;
  }
}

function renderPrediction(data) {
  const ctx = document.getElementById("price-chart");
  const labels = data.timeline.map((p) => p.time);
  const values = data.timeline.map((p) => p.price);
  if (priceChart) {
    priceChart.destroy();
  }
  priceChart = new Chart(ctx, {
    type: "line",
    data: {
      labels,
      datasets: [
        {
          label: "Predicted Price",
          data: values,
          borderColor: "#22c55e",
          backgroundColor: "rgba(34,197,94,0.15)",
          tension: 0.4,
        },
      ],
    },
    options: {
      responsive: true,
      scales: {
        y: {
          beginAtZero: false,
        },
      },
    },
  });
  document.getElementById(
    "prediction-summary"
  ).textContent = `${data.summary} (Model: ${data.model_used})`;
  document.getElementById("metric-peak-hours").textContent =
    data.peak_hours || "7–9 PM";
  document.getElementById("metric-accuracy").textContent =
    data.accuracy || "80% (demo)";
}

function renderRecommendations(data) {
  const list = document.getElementById("recommendations-list");
  list.innerHTML = "";
  data.items.forEach((item) => {
    const li = document.createElement("li");
    li.textContent = `${item.name} – ₹${item.price} (${item.reason})`;
    list.appendChild(li);
  });
  const best = document.getElementById("metric-best-restaurants");
  if (best) {
    best.textContent = data.best_restaurants.join(", ");
  }
}

// Cart
async function addToCartPlatform(dish, location, platformItem) {
  try {
    const res = await apiRequest("/add-to-cart/", "POST", {
      dish,
      location,
      platform: platformItem.name,
      total_price: platformItem.total_price,
    });
    renderCart(res.cart);
  } catch (err) {
    console.error(err);
  }
}

async function loadCart() {
  try {
    const res = await apiRequest("/get-cart/", "GET");
    renderCart(res.cart);
  } catch (err) {
    console.error(err);
  }
}

function renderCart(cart) {
  const container = document.getElementById("cart-items");
  if (!container) return;
  container.innerHTML = "";
  if (!cart.length) {
    container.textContent = "Cart is empty.";
    return;
  }
  cart.forEach((item) => {
    const div = document.createElement("div");
    div.className = "cart-item";
    div.innerHTML = `
      <span>
        <strong>${item.dish}</strong><br/>
        <small>${item.location || ""}</small>
      </span>
      <span class="cart-links">
        <a href="${item.zomato_link}" target="_blank">Zomato</a>
        <a href="${item.swiggy_link}" target="_blank">Swiggy</a>
        <button class="analysis-cart-btn" style="margin-left:0.5rem;">📊</button>
      </span>
    `;

    const btn = div.querySelector(".analysis-cart-btn");
    btn.addEventListener("click", async () => {
      if (!authToken) {
        window.location.href = "auth.html?next=index.html";
        return;
      }
      currentDish = item.dish;
      currentLocation = item.location;
      await loadAnalysis(item.dish, item.location);
    });

    container.appendChild(div);
  });
}

