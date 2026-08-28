const $ = (s) => document.querySelector(s);

let accessToken = localStorage.getItem("club_access");
let refreshToken = localStorage.getItem("club_refresh");

function setAuth(data) {
  accessToken = data.access;
  refreshToken = data.refresh;
  localStorage.setItem("club_access", accessToken);
  localStorage.setItem("club_refresh", refreshToken);
  updateNav();
}

function clearAuth() {
  accessToken = null;
  refreshToken = null;
  localStorage.removeItem("club_access");
  localStorage.removeItem("club_refresh");
  updateNav();
}

async function api(url, options = {}, retry = true) {
  const headers = {"Content-Type": "application/json", ...(options.headers || {})};
  if (accessToken) headers.Authorization = `Bearer ${accessToken}`;

  let response = await fetch(url, {...options, headers});

  if (response.status === 401 && retry && refreshToken) {
    const refreshResponse = await fetch("/api/auth/refresh/", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({refresh: refreshToken})
    });
    if (refreshResponse.ok) {
      const data = await refreshResponse.json();
      accessToken = data.access;
      localStorage.setItem("club_access", accessToken);
      return api(url, options, false);
    }
    clearAuth();
  }
  return response;
}

function openModal(id) { $(id).classList.remove("hidden"); }
function closeModal(id) { $(id).classList.add("hidden"); }

document.querySelectorAll("[data-close]").forEach(btn => btn.onclick = () => closeModal(btn.dataset.close));

$("#openLogin").onclick = () => { openModal("#authModal"); showLogin(); };
$("#openRegister").onclick = () => { openModal("#authModal"); showRegister(); };
$("#heroJoin").onclick = () => { openModal("#authModal"); showRegister(); };
$("#openDashboard").onclick = openDashboard;
$("#logoutBtn").onclick = () => { clearAuth(); closeModal("#dashboardModal"); closeModal("#adminModal"); };

function showLogin() {
  $("#loginPanel").classList.remove("hidden");
  $("#registerPanel").classList.add("hidden");
}
function showRegister() {
  $("#registerPanel").classList.remove("hidden");
  $("#loginPanel").classList.add("hidden");
}
$("#showRegister").onclick = showRegister;
$("#showLogin").onclick = showLogin;

$("#loginForm").onsubmit = async (e) => {
  e.preventDefault();
  $("#loginError").textContent = "";
  const form = new FormData(e.target);
  const response = await fetch("/api/auth/login/", {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify(Object.fromEntries(form))
  });
  const data = await response.json();
  if (!response.ok) {
    $("#loginError").textContent = data.detail || "Login failed.";
    return;
  }
  setAuth(data);
  closeModal("#authModal");
  openDashboard();
};

$("#registerForm").onsubmit = async (e) => {
  e.preventDefault();
  $("#registerError").textContent = "";
  const form = new FormData(e.target);
  const response = await fetch("/api/auth/register/", {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify(Object.fromEntries(form))
  });
  const data = await response.json();
  if (!response.ok) {
    const errors = Object.values(data).flat().join(" ");
    $("#registerError").textContent = errors || "Registration failed.";
    return;
  }
  setAuth(data);
  closeModal("#authModal");
  openDashboard();
};

async function getMe() {
  const r = await api("/api/me/");
  if (!r.ok) return null;
  return r.json();
}

async function openDashboard() {
  if (!accessToken) {
    openModal("#authModal");
    showLogin();
    return;
  }
  openModal("#dashboardModal");
  const me = await getMe();
  if (!me) return;

  const badges = me.badges.length
    ? me.badges.map(x => `<span>${x.badge.icon} ${x.badge.name}</span>`).join("")
    : `<span>🌱 Rookie</span>`;

  $("#dashboardContent").innerHTML = `
    <div class="kicker">MEMBER DASHBOARD</div>
    <div class="profile-top">
      <div><h2>${escapeHtml(me.display_name)}</h2><p class="muted">@${escapeHtml(me.username)} · ${escapeHtml(me.email)}</p></div>
      <div style="text-align:right"><div class="profile-xp">${me.xp} XP</div><div class="level">LEVEL ${me.level}</div></div>
    </div>
    <div class="dash-grid">
      <div class="dash-stat"><small>ACCOUNT</small><b>${me.is_staff ? "Club Admin" : "Member"}</b></div>
      <div class="dash-stat"><small>BADGES EARNED</small><b>${me.badges.length}</b></div>
    </div>
    <div class="kicker">ACHIEVEMENTS</div>
    <div class="earned">${badges}</div>
    <div class="history"><h3>Recent XP history</h3><div id="historyRows">Loading...</div></div>
    ${me.is_staff ? `<button id="adminFromMember" class="btn primary" style="margin-top:18px">Open Admin Dashboard</button>` : ""}
  `;
  const historyResponse = await api("/api/me/transactions/");
  if (historyResponse.ok) {
    const history = await historyResponse.json();
    $("#historyRows").innerHTML = history.length
      ? history.map(x => `<div class="history-row"><span>${escapeHtml(x.reason)}</span><b>+${x.points} XP</b></div>`).join("")
      : `<div class="muted">No achievements yet.</div>`;
  }
  if (me.is_staff) $("#adminFromMember").onclick = openAdmin;
}

async function loadLeaderboard() {
  const r = await fetch("/api/leaderboard/");
  const members = await r.json();
  $("#leaderboardList").innerHTML = members.length
    ? members.slice(0, 20).map((m, i) => `
      <div class="leader-row">
        <div class="ranknum">${i + 1}</div>
        <div><div class="member-name">${escapeHtml(m.display_name)}</div><div class="member-sub">Level ${m.level} · ${m.badges.length} badge(s)</div></div>
        <div class="xp-value">${m.xp} XP</div>
      </div>`).join("")
    : `<div class="loading">No members yet. Be the first!</div>`;
}

async function openAdmin() {
  closeModal("#dashboardModal");
  openModal("#adminModal");
  await loadAdminMembers();
}

async function loadAdminMembers() {
  const r = await api("/api/admin/members/");
  if (!r.ok) {
    $("#adminMembers").innerHTML = `<p class="error">You do not have admin access.</p>`;
    return;
  }
  const members = await r.json();
  $("#memberSelect").innerHTML = members.map(m =>
    `<option value="${m.id}">${escapeHtml(m.display_name)} (@${escapeHtml(m.username)}) — ${m.xp} XP</option>`
  ).join("");
  $("#adminMembers").innerHTML = members.map(m =>
    `<div class="admin-member"><b>${escapeHtml(m.display_name)} <span>@${escapeHtml(m.username)}</span></b><strong>${m.xp} XP · Level ${m.level}</strong></div>`
  ).join("");
}

$("#awardBtn").onclick = async () => {
  $("#awardMessage").textContent = "Saving...";
  const payload = {
    member_id: Number($("#memberSelect").value),
    points: Number($("#pointsInput").value),
    reason: $("#reasonInput").value.trim()
  };
  if (!payload.reason) {
    $("#awardMessage").textContent = "Enter an achievement/reason.";
    return;
  }
  const r = await api("/api/admin/award-points/", {
    method: "POST",
    body: JSON.stringify(payload)
  });
  const data = await r.json();
  if (!r.ok) {
    $("#awardMessage").textContent = data.detail || "Could not award points.";
    return;
  }
  const badges = data.new_badges?.length
    ? " New badge(s): " + data.new_badges.map(b => `${b.icon} ${b.name}`).join(", ")
    : "";
  $("#awardMessage").textContent = `✓ ${data.member.display_name} now has ${data.member.xp} XP.${badges}`;
  $("#reasonInput").value = "";
  await loadAdminMembers();
  await loadLeaderboard();
};

function updateNav() {
  const logged = !!accessToken;
  $("#openLogin").classList.toggle("hidden", logged);
  $("#openRegister").classList.toggle("hidden", logged);
  $("#openDashboard").classList.toggle("hidden", !logged);
  $("#logoutBtn").classList.toggle("hidden", !logged);
}

function escapeHtml(value) {
  return String(value).replace(/[&<>"']/g, c => ({
    "&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#039;"
  }[c]));
}

updateNav();
loadLeaderboard();

if (accessToken) {
  getMe().then(me => {
    if (!me) clearAuth();
  });
}
