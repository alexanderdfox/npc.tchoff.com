/**
 * tchoff.com — NPC Dialogue API
 * Landing, API details for users, chat console
 */

const API_BASE = "/api";
const TOKEN_KEY = "tchoff_token";

let currentGame = null;
let currentNpc = null;
let chatHistory = [];
let currentUser = null;

function apiOrigin() {
  return window.location.origin;
}

const elements = {
  navAuth: document.getElementById("navAuth"),
  heroSignUpBtn: document.getElementById("heroSignUpBtn"),
  navLoginBtn: document.getElementById("navLoginBtn"),
  navRegisterBtn: document.getElementById("navRegisterBtn"),
  gameTabs: document.getElementById("gameTabs"),
  npcList: document.getElementById("npcList"),
  chatHeader: document.getElementById("chatHeader"),
  messages: document.getElementById("messages"),
  chatForm: document.getElementById("chatForm"),
  messageInput: document.getElementById("messageInput"),
  sendBtn: document.getElementById("sendBtn"),
  authModal: document.getElementById("authModal"),
  authModalTitle: document.getElementById("authModalTitle"),
  authForm: document.getElementById("authForm"),
  authEmail: document.getElementById("authEmail"),
  authPassword: document.getElementById("authPassword"),
  authSubmit: document.getElementById("authSubmit"),
  authSwitch: document.getElementById("authSwitch"),
  authError: document.getElementById("authError"),
  authClose: document.getElementById("authClose"),
  newGameBtn: document.getElementById("newGameBtn"),
  newGameModal: document.getElementById("newGameModal"),
  newGameForm: document.getElementById("newGameForm"),
  newGameName: document.getElementById("newGameName"),
  newGameSlug: document.getElementById("newGameSlug"),
  newGameError: document.getElementById("newGameError"),
  newGameClose: document.getElementById("newGameClose"),
  apiBaseUrl: document.getElementById("apiBaseUrl"),
  apiDetails: document.getElementById("apiDetails"),
  apiDetailsAuth: document.getElementById("apiDetailsAuth"),
  apiBase: document.getElementById("apiBase"),
  tokenPreview: document.getElementById("tokenPreview"),
  apiCurl: document.getElementById("apiCurl"),
  copyTokenBtn: document.getElementById("copyTokenBtn"),
  copyCurlBtn: document.getElementById("copyCurlBtn"),
  copyBaseBtn: document.getElementById("copyBaseBtn"),
};

function getToken() {
  return localStorage.getItem(TOKEN_KEY);
}

function setToken(token) {
  if (token) localStorage.setItem(TOKEN_KEY, token);
  else localStorage.removeItem(TOKEN_KEY);
}

function authHeaders() {
  const token = getToken();
  return token ? { Authorization: `Bearer ${token}` } : {};
}

async function fetchGames() {
  const token = getToken();
  const url = token ? `${API_BASE}/games` : `${API_BASE}/public/games`;
  const res = await fetch(url, { headers: authHeaders() });
  if (!res.ok) throw new Error(res.status === 401 ? "Session expired" : "Failed to load games");
  return res.json();
}

async function fetchNpcs(gameId) {
  const res = await fetch(`${API_BASE}/public/npcs?game_id=${encodeURIComponent(gameId)}`);
  if (!res.ok) throw new Error("Failed to load NPCs");
  return res.json();
}

async function checkAuth() {
  const token = getToken();
  if (!token) return null;
  try {
    const res = await fetch(`${API_BASE}/auth/me`, { headers: authHeaders() });
    if (!res.ok) return null;
    return await res.json();
  } catch {
    return null;
  }
}

function escapeHtml(text) {
  const div = document.createElement("div");
  div.textContent = text;
  return div.innerHTML;
}

function updateAuthUI(user) {
  currentUser = user;
  const base = apiOrigin();

  // Nav
  if (user) {
    elements.navAuth.innerHTML = `
      <span class="user-email">${escapeHtml(user.email)}</span>
      <button type="button" class="btn-ghost" id="logoutBtn">Log out</button>
    `;
    document.getElementById("logoutBtn").addEventListener("click", logout);
    elements.newGameBtn?.classList.add("visible");

    // API details for logged-in users
    elements.apiDetails.style.display = "none";
    elements.apiDetailsAuth.style.display = "block";
    elements.apiBaseUrl.textContent = `${base}/api`;
    elements.apiBase.textContent = `${base}/api`;
    elements.tokenPreview.textContent = `Bearer ${getToken().slice(0, 20)}...`;
    const curl = `curl -H "Authorization: Bearer YOUR_TOKEN" ${base}/api/games`;
    elements.apiCurl.textContent = curl;

    if (elements.copyBaseBtn) {
      elements.copyBaseBtn.onclick = () => copyToClipboard(`${base}/api`, elements.copyBaseBtn);
    }
    if (elements.copyTokenBtn) {
      elements.copyTokenBtn.onclick = () => copyToClipboard(getToken(), elements.copyTokenBtn);
    }
    if (elements.copyCurlBtn) {
      elements.copyCurlBtn.onclick = () => copyToClipboard(curl.replace("YOUR_TOKEN", getToken()), elements.copyCurlBtn);
    }
  } else {
    elements.navAuth.innerHTML = `
      <button type="button" class="btn-ghost" id="navLoginBtn">Log in</button>
      <button type="button" class="btn-primary" id="navRegisterBtn">Sign up</button>
    `;
    bindNavAuth();
    elements.newGameBtn?.classList.remove("visible");
    elements.apiDetails.style.display = "block";
    elements.apiDetailsAuth.style.display = "none";
    elements.apiBaseUrl.textContent = `${base}/api`;
  }
}

function bindNavAuth() {
  document.getElementById("navLoginBtn")?.addEventListener("click", () => openAuthModal("login"));
  document.getElementById("navRegisterBtn")?.addEventListener("click", () => openAuthModal("register"));
}

function copyToClipboard(text, btn) {
  navigator.clipboard.writeText(text).then(() => {
    const target = btn || event?.target;
    if (target) {
      const orig = target.textContent;
      target.textContent = "Copied!";
      setTimeout(() => { target.textContent = orig; }, 1500);
    }
  });
}

function logout() {
  setToken(null);
  currentUser = null;
  updateAuthUI(null);
  loadGames();
}

let authMode = "login";

function openAuthModal(mode) {
  authMode = mode;
  elements.authModalTitle.textContent = mode === "login" ? "Log in" : "Create account";
  elements.authSubmit.textContent = mode === "login" ? "Log in" : "Sign up";
  elements.authSwitch.textContent = mode === "login" ? "Create account instead" : "Log in instead";
  elements.authError.textContent = "";
  elements.authForm.reset();
  elements.authModal.showModal();
}

function closeAuthModal() {
  elements.authModal.close();
}

async function submitAuth(e) {
  e.preventDefault();
  elements.authError.textContent = "";
  const email = elements.authEmail.value.trim();
  const password = elements.authPassword.value;

  try {
    const endpoint = authMode === "login" ? "/auth/login" : "/auth/register";
    const res = await fetch(`${API_BASE}${endpoint}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ email, password }),
    });
    const data = await res.json();

    if (!res.ok) {
      const msg = Array.isArray(data.detail)
        ? data.detail.map((d) => d.msg || JSON.stringify(d)).join(", ")
        : (data.detail?.toString?.() || data.detail || "Request failed");
      throw new Error(msg);
    }

    setToken(data.token);
    updateAuthUI(data.user);
    closeAuthModal();
    loadGames();
  } catch (err) {
    elements.authError.textContent = err.message;
  }
}

function renderNpcCard(npc) {
  const card = document.createElement("div");
  card.className = "npc-card";
  card.dataset.id = npc.id;
  card.innerHTML = `<span class="name">${escapeHtml(npc.name)}</span>`;
  card.addEventListener("click", () => selectNpc(npc));
  return card;
}

function selectNpc(npc) {
  currentNpc = npc;
  chatHistory = [];
  document.querySelectorAll(".npc-card").forEach((c) => c.classList.remove("active"));
  document.querySelector(`.npc-card[data-id="${npc.id}"]`)?.classList.add("active");
  elements.chatHeader.innerHTML = `Chat with ${escapeHtml(npc.name)}`;
  elements.messages.innerHTML = "";
  elements.messageInput.focus();
}

function selectGame(game) {
  currentGame = game;
  currentNpc = null;
  chatHistory = [];
  document.querySelectorAll(".game-tab").forEach((t) => t.classList.remove("active"));
  document.querySelector(`.game-tab[data-id="${game.id}"]`)?.classList.add("active");
  loadNpcsForGame(game.id);
  elements.chatHeader.innerHTML = '<span class="placeholder">Select an NPC to start chatting</span>';
  elements.messages.innerHTML = "";
}

function addMessage(role, content, isUser = role === "user") {
  const div = document.createElement("div");
  div.className = `message ${isUser ? "user" : "npc"}`;
  const roleLabel = isUser ? "You" : currentNpc?.name ?? "NPC";
  div.innerHTML = `<div class="role">${escapeHtml(roleLabel)}</div>${escapeHtml(content)}`;
  elements.messages.appendChild(div);
  elements.messages.scrollTop = elements.messages.scrollHeight;
}

function addLoadingDots() {
  const div = document.createElement("div");
  div.className = "message npc loading-dots";
  div.innerHTML = `
    <div class="role">${escapeHtml(currentNpc?.name ?? "NPC")}</div>
    <div class="loading"><span></span><span></span><span></span></div>
  `;
  elements.messages.appendChild(div);
  elements.messages.scrollTop = elements.messages.scrollHeight;
}

async function sendMessage(text) {
  if (!currentGame || !currentNpc || !text.trim()) return;

  if (!currentUser) {
    elements.messageInput.value = text.trim();  // Keep their text
    addMessage("assistant", "Log in to chat with NPCs.");
    openAuthModal("login");
    return;
  }

  const message = text.trim();
  elements.messageInput.value = "";
  addMessage("user", message);
  chatHistory.push({ role: "user", content: message });

  addLoadingDots();
  elements.sendBtn.disabled = true;

  try {
    const res = await fetch(`${API_BASE}/chat`, {
      method: "POST",
      headers: { "Content-Type": "application/json", ...authHeaders() },
      body: JSON.stringify({
        game_id: currentGame.id,
        npc_id: currentNpc.id,
        message,
        history: chatHistory.slice(0, -1).map((m) => ({ role: m.role, content: m.content })),
      }),
    });
    const data = await res.json();

    if (res.status === 401) {
      setToken(null);
      updateAuthUI(null);
      addMessage("assistant", "Session expired. Log in again to chat.");
      openAuthModal("login");
      return;
    }
    if (!res.ok) throw new Error(data.detail || data.error || "Request failed");

    addMessage("assistant", data.reply);
    chatHistory.push({ role: "assistant", content: data.reply });
  } catch (err) {
    addMessage("assistant", `Sorry, something went wrong: ${err.message}`);
  } finally {
    document.querySelector(".loading-dots")?.remove();
    elements.sendBtn.disabled = false;
    elements.messageInput.focus();
  }
}

elements.chatForm.addEventListener("submit", (e) => {
  e.preventDefault();
  sendMessage(elements.messageInput.value);
});

async function loadNpcsForGame(gameId) {
  elements.npcList.innerHTML = "";
  try {
    const { npcs } = await fetchNpcs(gameId);
    npcs.forEach((npc) => elements.npcList.appendChild(renderNpcCard(npc)));
  } catch (err) {
    elements.npcList.innerHTML = `<p class="error">${escapeHtml(err.message)}</p>`;
  }
}

async function createGame(e) {
  e.preventDefault();
  const name = elements.newGameName.value.trim();
  let slug = elements.newGameSlug.value.trim();
  if (!slug) slug = name.toLowerCase().replace(/\s+/g, "-").replace(/[^a-z0-9_-]/g, "");
  elements.newGameError.textContent = "";

  try {
    const res = await fetch(`${API_BASE}/games`, {
      method: "POST",
      headers: { "Content-Type": "application/json", ...authHeaders() },
      body: JSON.stringify({ name, slug }),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail?.toString?.() || "Failed to create game");
    elements.newGameModal.close();
    elements.newGameForm.reset();
    loadGames();
  } catch (err) {
    elements.newGameError.textContent = err.message;
  }
}

async function loadGames() {
  elements.gameTabs.innerHTML = "";
  currentGame = null;
  currentNpc = null;
  elements.chatHeader.innerHTML = '<span class="placeholder">Select an NPC to start chatting</span>';
  elements.messages.innerHTML = "";

  try {
    const { games } = await fetchGames();
    games.forEach((game) => {
      const tab = document.createElement("button");
      tab.type = "button";
      tab.className = "game-tab";
      tab.dataset.id = game.id;
      tab.textContent = game.name;
      tab.addEventListener("click", () => selectGame(game));
      elements.gameTabs.appendChild(tab);
    });
    if (games.length > 0) selectGame(games[0]);
    else if (!currentUser) {
      elements.gameTabs.innerHTML = '<p class="empty-hint">Log in to create your games</p>';
    }
  } catch (err) {
    elements.gameTabs.innerHTML = `<p class="error">${escapeHtml(err.message)}</p>`;
    setToken(null);
    updateAuthUI(null);
  }
}

async function init() {
  elements.authForm.addEventListener("submit", submitAuth);
  elements.authSwitch.addEventListener("click", () => {
    authMode = authMode === "login" ? "register" : "login";
    openAuthModal(authMode);
  });
  elements.authClose.addEventListener("click", closeAuthModal);
  elements.authModal.addEventListener("click", (e) => { if (e.target === elements.authModal) closeAuthModal(); });

  elements.newGameForm?.addEventListener("submit", createGame);
  elements.newGameClose?.addEventListener("click", () => elements.newGameModal.close());
  elements.newGameModal?.addEventListener("click", (e) => { if (e.target === elements.newGameModal) elements.newGameModal.close(); });
  elements.newGameBtn?.addEventListener("click", () => {
    elements.newGameError.textContent = "";
    elements.newGameForm.reset();
    elements.newGameModal.showModal();
  });
  elements.newGameName?.addEventListener("input", () => {
    if (!elements.newGameSlug.value) {
      elements.newGameSlug.value = elements.newGameName.value.toLowerCase().replace(/\s+/g, "-").replace(/[^a-z0-9_-]/g, "");
    }
  });

  elements.heroSignUpBtn?.addEventListener("click", () => openAuthModal("register"));
  bindNavAuth();

  document.querySelectorAll(".btn-pricing[data-tier='free'], .btn-pricing[data-tier='pro']").forEach((btn) => {
    btn.addEventListener("click", () => openAuthModal("register"));
  });
  document.querySelectorAll(".btn-pricing[data-tier='enterprise']").forEach((btn) => {
    btn.addEventListener("click", () => {
      window.location.href = "mailto:sales@tchoff.com?subject=Enterprise%20inquiry";
    });
  });

  elements.apiBaseUrl.textContent = `${apiOrigin()}/api`;

  const user = await checkAuth();
  updateAuthUI(user);

  await loadGames();
}

init();
