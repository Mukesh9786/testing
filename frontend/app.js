const API = "http://127.0.0.1:8000";
let token = localStorage.getItem("processAssistToken");

const loginScreen = document.querySelector("#loginScreen");
const app = document.querySelector("#app");

async function api(path, options = {}) {
  const headers = {"Content-Type": "application/json", ...(options.headers || {})};
  if (token) headers.Authorization = `Bearer ${token}`;
  const response = await fetch(API + path, {...options, headers});
  if (!response.ok) throw new Error((await response.json()).detail || "Request failed");
  return response.json();
}

function showApp(show) {
  loginScreen.classList.toggle("hidden", show);
  app.classList.toggle("hidden", !show);
}

document.querySelector("#loginForm").addEventListener("submit", async event => {
  event.preventDefault();
  const username = document.querySelector("#username").value;
  const password = document.querySelector("#password").value;
  try {
    const result = await api("/api/auth/login", {method:"POST", body:JSON.stringify({username,password})});
    token = result.access_token;
    localStorage.setItem("processAssistToken", token);
    localStorage.setItem("processAssistRole", result.role);
    showApp(true);
    document.querySelector("#roleBadge").textContent = result.role;
    document.querySelector("#chatUser").textContent = username[0].toUpperCase();
    await loadDashboard();
  } catch (error) {
    document.querySelector("#loginError").textContent = error.message;
  }
});

document.querySelector("#logoutBtn").addEventListener("click", () => {
  token = null;
  localStorage.removeItem("processAssistToken");
  showApp(false);
});

async function loadDashboard() {
  try {
    const data = await api("/api/dashboard");
    renderSummary(data.summary);
    renderFeed(data.feed_rate);
    renderKpis(data.kpi_table);
  } catch (error) {
    document.querySelector("#kpiTable").innerHTML = `<p>${error.message}</p>`;
  }
}

function renderSummary(items) {
  document.querySelector("#summary").innerHTML = items.map(item => `
    <article class="summary-card"><span>${item.name}</span>
      <em class="${item.trend}">${item.change >= 0 ? "↗" : "↘"} ${Math.abs(item.change)}%</em>
      <strong>${item.value} <small>${item.unit}</small></strong>
    </article>`).join("");
}

function renderFeed(feed) {
  document.querySelector("#feedValue").textContent = `${feed.value.toLocaleString()} ${feed.unit}`;
  document.querySelector("#feedChange").textContent = "→ 0%";
}

function renderKpis(items) {
  document.querySelector("#attentionCount").textContent = `Needs attention ${items.filter(x => x.status !== "Normal").length}`;
  const header = `<div class="kpi-row header"><span>KPI Name</span><span>Status</span><span>Latest</span><span>Min</span><span>Max</span><span>Baseline</span><span>Change</span></div>`;
  const rows = items.map(kpi => `<div class="kpi-row">
    <span>${kpi.name}</span><span class="status">✓ ${kpi.status}</span><span>${kpi.latest}</span>
    <span>${kpi.min}</span><span>${kpi.max}</span><span>${kpi.baseline}</span><span>${kpi.change}%</span>
  </div>`).join("");
  document.querySelector("#kpiTable").innerHTML = header + rows;
}

document.querySelector("#kpiSearch").addEventListener("input", async event => {
  const query = event.target.value.trim();
  try {
    const data = await api("/api/kpis" + (query ? `?category=${encodeURIComponent(query)}` : ""));
    renderKpis(data.kpi_table);
  } catch (_) {}
});

function addChatMessage(text, type) {
  const message = document.createElement("div");
  message.className = `chat-bubble ${type}`;
  message.textContent = text;
  document.querySelector("#chatMessages").appendChild(message);
  message.scrollIntoView();
}

async function sendChat(message) {
  addChatMessage(message, "user");
  try {
    const response = await api("/api/chat", {method:"POST",body:JSON.stringify({message})});
    addChatMessage(response.reply, "bot");
  } catch (error) {
    addChatMessage(error.message, "bot");
  }
}

document.querySelector("#chatForm").addEventListener("submit", event => {
  event.preventDefault();
  const input = document.querySelector("#chatInput");
  if (input.value.trim()) sendChat(input.value.trim());
  input.value = "";
});

document.querySelectorAll("[data-message]").forEach(button =>
  button.addEventListener("click", () => sendChat(button.dataset.message)));
document.querySelector("#clearChat").addEventListener("click", () => {
  document.querySelector("#chatMessages").innerHTML = '<p class="welcome">Welcome back</p><p class="prompt">How can I help you today?</p>';
});

if (token) {
  showApp(true);
  document.querySelector("#roleBadge").textContent = localStorage.getItem("processAssistRole") || "";
  loadDashboard();
}
