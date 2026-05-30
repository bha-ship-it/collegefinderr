const state = {
  view: "discover",
  filters: {},
  colleges: [],
  meta: {},
  options: { programs: [], states: [], types: [], exams: [] },
  compare: JSON.parse(localStorage.getItem("compare") || "[]"),
  token: localStorage.getItem("token") || "",
  user: JSON.parse(localStorage.getItem("user") || "null"),
  saved: null,
};

const app = document.querySelector("#app");

const money = (value) => {
  if (value >= 10000000) return `Rs ${(value / 10000000).toFixed(1)} Cr`;
  return `Rs ${(value / 100000).toFixed(value >= 1000000 ? 1 : 0)} L`;
};

const api = async (path, options = {}) => {
  const response = await fetch(path, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      ...(state.token ? { Authorization: `Bearer ${state.token}` } : {}),
      ...(options.headers || {}),
    },
  });
  const payload = await response.json();
  if (!response.ok) throw new Error(payload.error || "Request failed");
  return payload;
};

const setUser = (payload) => {
  state.token = payload.token;
  state.user = payload.user;
  localStorage.setItem("token", payload.token);
  localStorage.setItem("user", JSON.stringify(payload.user));
};

const logout = () => {
  state.token = "";
  state.user = null;
  state.saved = null;
  localStorage.removeItem("token");
  localStorage.removeItem("user");
  render();
};

const setView = async (view, params = {}) => {
  state.view = view;
  state.error = "";
  if (view === "discover") await loadColleges(params);
  if (view === "saved") await loadSaved();
  render();
};

const loadOptions = async () => {
  state.options = await api("/api/filters");
};

const loadColleges = async (updates = {}) => {
  state.filters = { page: 1, pageSize: 6, sort: "rating_desc", ...state.filters, ...updates };
  const query = new URLSearchParams();
  Object.entries(state.filters).forEach(([key, value]) => {
    if (value !== undefined && value !== "") query.set(key, value);
  });
  const payload = await api(`/api/colleges?${query}`);
  state.colleges = payload.items;
  state.meta = payload;
};

const loadSaved = async () => {
  if (!state.user) return;
  state.saved = await api("/api/saved");
};

const saveCollege = async (college) => {
  if (!state.user) return setView("auth");
  if (college.saved) await api(`/api/saved/${college.id}`, { method: "DELETE" });
  else await api("/api/saved", { method: "POST", body: JSON.stringify({ collegeId: college.id }) });
  if (state.view === "discover") await loadColleges({ page: state.filters.page || 1 });
  if (state.view === "saved") await loadSaved();
  if (state.view === "detail" && state.detail?.id === college.id) state.detail.saved = !college.saved;
  render();
};

const toggleCompare = (college) => {
  const exists = state.compare.find((item) => item.id === college.id);
  state.compare = exists ? state.compare.filter((item) => item.id !== college.id) : [...state.compare, college].slice(-3);
  localStorage.setItem("compare", JSON.stringify(state.compare));
  render();
};

const openDetail = async (slug) => {
  state.view = "detail";
  state.detail = null;
  render();
  const payload = await api(`/api/colleges/${slug}`);
  state.detail = payload.college;
  render();
};

const nav = () => `
  <header class="topbar">
    <button class="brand" onclick="setView('discover')"><span class="brand-mark">C</span><span>College Compass</span></button>
    <nav class="nav">
      <button class="${state.view === "discover" ? "active" : ""}" onclick="setView('discover')">Search</button>
      <button class="${state.view === "predictor" ? "active" : ""}" onclick="setView('predictor')">Predictor</button>
      <button class="${state.view === "compare" ? "active" : ""}" onclick="setView('compare')">Compare ${state.compare.length ? `(${state.compare.length})` : ""}</button>
      <button class="${state.view === "saved" ? "active" : ""}" onclick="setView('${state.user ? "saved" : "auth"}')">Saved</button>
      ${state.user ? `<button class="ghost" onclick="logout()">Sign out</button>` : `<button class="secondary" onclick="setView('auth')">Sign in</button>`}
    </nav>
  </header>`;

const hero = () => `
  <section class="hero">
    <div class="hero-copy">
      <span class="eyebrow">Admissions discovery workspace</span>
      <h1>Find colleges you can actually decide between.</h1>
      <p class="lede">Search across fees, ratings, placements, programs, and location. Compare realistic shortlists and use rank matching to see where you stand.</p>
      <div class="hero-metrics">
        <div><strong>${state.meta.total || 0}</strong><span>database colleges</span></div>
        <div><strong>${state.options.states.length || 0}</strong><span>states and UTs</span></div>
        <div><strong>${state.options.programs.length || 0}</strong><span>program tracks</span></div>
      </div>
      <div class="actions">
        <button class="primary" onclick="document.querySelector('#search').focus()">Start search</button>
        <button class="secondary" onclick="setView('predictor')">Try predictor</button>
      </div>
    </div>
    <div class="hero-photo" role="img" aria-label="Students walking across a college campus"></div>
  </section>`;

const searchPanel = () => `
  <section class="search-panel">
    <div class="field">
      <label for="search">Search</label>
      <input id="search" placeholder="College, city, or state" value="${state.filters.search || ""}" oninput="debouncedSearch(this.value)" />
    </div>
    ${selectField("program", "Program", state.options.programs)}
    ${selectField("state", "State", state.options.states)}
    ${selectField("type", "Type", state.options.types)}
    <button class="primary" onclick="loadColleges({page:1}).then(render)">Apply</button>
  </section>`;

const selectField = (key, label, options) => `
  <div class="field">
    <label>${label}</label>
    <select onchange="loadColleges({${key}: this.value, page: 1}).then(render)">
      <option value="">Any</option>
      ${options.map((option) => `<option value="${option}" ${state.filters[key] === option ? "selected" : ""}>${option}</option>`).join("")}
    </select>
  </div>`;

let searchTimer;
const debouncedSearch = (value) => {
  clearTimeout(searchTimer);
  searchTimer = setTimeout(() => loadColleges({ search: value, page: 1 }).then(render), 240);
};

const filterSidebar = () => `
  <aside class="panel filters">
    <h3>Refine results</h3>
    <div class="field">
      <label>Max annual fees</label>
      <select onchange="loadColleges({maxFee:this.value,page:1}).then(render)">
        <option value="">Any budget</option>
        ${[600000, 800000, 1000000, 1500000, 2500000].map((fee) => `<option value="${fee}" ${String(state.filters.maxFee) === String(fee) ? "selected" : ""}>Under ${money(fee)}</option>`).join("")}
      </select>
    </div>
    <div class="field">
      <label>Minimum rating</label>
      <select onchange="loadColleges({minRating:this.value,page:1}).then(render)">
        <option value="">Any rating</option>
        ${[4.5, 4.2, 4.0, 3.8].map((rating) => `<option value="${rating}" ${String(state.filters.minRating) === String(rating) ? "selected" : ""}>${rating}+ stars</option>`).join("")}
      </select>
    </div>
    <div class="field">
      <label>Sort</label>
      <select onchange="loadColleges({sort:this.value,page:1}).then(render)">
        ${[
          ["rating_desc", "Highest rated"],
          ["package_desc", "Best placements"],
          ["fees_asc", "Lowest fees"],
          ["fees_desc", "Highest fees"],
        ].map(([value, label]) => `<option value="${value}" ${state.filters.sort === value ? "selected" : ""}>${label}</option>`).join("")}
      </select>
    </div>
    <button class="ghost" onclick="state.filters={page:1,pageSize:6,sort:'rating_desc'}; loadColleges().then(render)">Reset filters</button>
  </aside>`;

const collegeCard = (college) => {
  const inCompare = state.compare.some((item) => item.id === college.id);
  return `
    <article class="card college-card">
      <div class="thumb" style="background-image:url('${college.image}')"></div>
      <div class="card-body">
        <div>
          <div class="row"><h3>${college.name}</h3><span class="chip">${college.rating.toFixed(1)}</span></div>
          <p class="muted meta-line">${college.location} &middot; ${college.type}</p>
        </div>
        <div class="chips">${college.programs.slice(0, 3).map((p) => `<span class="chip">${p}</span>`).join("")}</div>
        <div class="stats">
          <div class="stat"><small>Fees</small><strong>${money(college.fees)}</strong></div>
          <div class="stat"><small>Avg pkg</small><strong>${money(college.avgPackage)}</strong></div>
          <div class="stat"><small>High pkg</small><strong>${money(college.highestPackage)}</strong></div>
        </div>
        <div class="actions">
          <button class="primary" onclick="openDetail('${college.slug}')">View</button>
          <button class="secondary" onclick='toggleCompare(${JSON.stringify(college)})'>${inCompare ? "Remove" : "Compare"}</button>
          <button class="ghost" onclick='saveCollege(${JSON.stringify(college)})'>${college.saved ? "Saved" : "Save"}</button>
        </div>
      </div>
    </article>`;
};

const discover = () => `
  ${hero()}
  ${searchPanel()}
  <section class="coverage-strip">
    <span>Coverage across ${state.options.states.length} Indian states and union territories</span>
    <span>${state.meta.total || 0} colleges from the SQLite database</span>
    <span>Search, compare, predict, and save in one flow</span>
  </section>
  <section class="content-grid">
    ${filterSidebar()}
    <main>
      <div class="results-head">
        <div><h2>${state.meta.total || 0} colleges</h2><p class="muted">Page ${state.meta.page || 1} of ${state.meta.totalPages || 1}</p></div>
      </div>
      <div class="college-grid">${state.colleges.map(collegeCard).join("") || `<div class="empty">No colleges match these filters.</div>`}</div>
      <div class="row section">
        <button class="secondary" ${state.meta.page <= 1 ? "disabled" : ""} onclick="loadColleges({page:${(state.meta.page || 1) - 1}}).then(render)">Previous</button>
        <button class="secondary" ${state.meta.page >= state.meta.totalPages ? "disabled" : ""} onclick="loadColleges({page:${(state.meta.page || 1) + 1}}).then(render)">Next</button>
      </div>
    </main>
  </section>
  ${compareBar()}`;

const detail = () => {
  const c = state.detail;
  if (!c) return `<main class="layout"><div class="empty">Loading college details...</div></main>`;
  return `
    <main class="layout">
      <button class="ghost" onclick="setView('discover')">Back to results</button>
      <section class="detail-hero section" style="background-image:linear-gradient(180deg,rgba(0,0,0,.05),rgba(0,0,0,.62)),url('${c.image}')">
        <div><h1>${c.name}</h1><p>${c.location} &middot; ${c.type} &middot; ${c.rating.toFixed(1)} rating</p></div>
      </section>
      <section class="split section">
        <div>
          <div class="panel card-body"><h2>Overview</h2><p class="lede">${c.overview}</p><div class="chips">${c.highlights.map((h) => `<span class="chip">${h}</span>`).join("")}</div></div>
          <div class="panel card-body section"><h2>Courses</h2>${table(["Course", "Duration", "Seats", "Fees"], c.courses.map((x) => [x.name, x.duration, x.seats, money(x.fees)]))}</div>
          <div class="panel card-body section"><h2>Reviews</h2>${c.reviews.map((r) => `<div class="stat"><strong>${r.author} &middot; ${r.rating}</strong><p class="muted">${r.text}</p></div>`).join("")}</div>
        </div>
        <aside class="panel card-body">
          <h2>Placement snapshot</h2>
          <div class="stats">
            <div class="stat"><small>Fees</small><strong>${money(c.fees)}</strong></div>
            <div class="stat"><small>Avg pkg</small><strong>${money(c.avgPackage)}</strong></div>
            <div class="stat"><small>High pkg</small><strong>${money(c.highestPackage)}</strong></div>
          </div>
          <h3>Accepted exams</h3>
          ${table(["Exam", "Closing rank"], c.cutoffs.map((x) => [x.exam, x.closing_rank]))}
          <div class="actions"><button class="secondary" onclick='toggleCompare(${JSON.stringify(c)})'>Compare</button><button class="ghost" onclick='saveCollege(${JSON.stringify(c)})'>${c.saved ? "Saved" : "Save"}</button></div>
        </aside>
      </section>
    </main>`;
};

const table = (headers, rows) => `
  <table class="table"><thead><tr>${headers.map((h) => `<th>${h}</th>`).join("")}</tr></thead><tbody>${rows.map((row) => `<tr>${row.map((cell) => `<td>${cell}</td>`).join("")}</tr>`).join("")}</tbody></table>`;

const compareBar = () => state.compare.length ? `
  <section class="panel compare-bar">
    <div><strong>${state.compare.length} selected</strong><p class="muted">${state.compare.map((c) => c.name).join(", ")}</p></div>
    <div class="actions"><button class="ghost" onclick="state.compare=[];localStorage.removeItem('compare');render()">Clear</button><button class="primary" onclick="setView('compare')">Compare now</button></div>
  </section>` : "";

const compareView = () => {
  if (state.compare.length < 2) return `<main class="layout"><div class="empty">Select 2 or 3 colleges from search to compare.</div></main>`;
  const rows = [
    ["Location", (c) => c.location],
    ["Fees", (c) => money(c.fees)],
    ["Avg package", (c) => money(c.avgPackage)],
    ["Highest package", (c) => money(c.highestPackage)],
    ["Rating", (c) => c.rating.toFixed(1)],
  ];
  return `
    <main class="layout">
      <div class="row"><h1>Compare shortlist</h1><button class="primary" onclick="saveComparison()">Save comparison</button></div>
      <section class="compare-grid section">
        ${state.compare.map((c) => `<article class="card"><div class="thumb" style="height:150px;background-image:url('${c.image}')"></div><div class="card-body"><h3>${c.name}</h3>${rows.map(([label, fn]) => `<div class="stat"><small>${label}</small><strong>${fn(c)}</strong></div>`).join("")}</div></article>`).join("")}
      </section>
    </main>`;
};

const saveComparison = async () => {
  if (!state.user) return setView("auth");
  await api("/api/comparisons", { method: "POST", body: JSON.stringify({ collegeIds: state.compare.map((c) => c.id) }) });
  alert("Comparison saved");
};

const predictor = () => `
  <main class="layout predictor">
    <section class="panel card-body">
      <h1>Rank predictor</h1>
      <p class="muted">Enter an exam and rank to match against database cutoffs.</p>
      <div class="field"><label>Exam</label><select id="exam">${(state.options.exams.length ? state.options.exams : ["JEE Main", "CUET", "CAT"]).map((e) => `<option>${e}</option>`).join("")}</select></div>
      <div class="field"><label>Rank</label><input id="rank" type="number" min="1" placeholder="Example: 18000" /></div>
      <button class="primary" onclick="runPredictor()">Find matches</button>
    </section>
    <section id="predictResults" class="section"></section>
  </main>`;

const runPredictor = async () => {
  const exam = document.querySelector("#exam").value;
  const rank = document.querySelector("#rank").value;
  const target = document.querySelector("#predictResults");
  target.innerHTML = `<div class="empty">Checking cutoffs...</div>`;
  const payload = await api(`/api/predict?exam=${encodeURIComponent(exam)}&rank=${rank}`);
  target.innerHTML = payload.items.length
    ? `<div class="college-grid">${payload.items.map((c) => collegeCard({ ...c, saved: false })).join("")}</div>`
    : `<div class="empty">No cutoff data found for that exam yet.</div>`;
};

const auth = () => `
  <main class="layout">
    <section class="panel auth-box">
      <h1>Sign in</h1>
      <p class="muted">Create an account to save colleges and comparison sets.</p>
      <div class="field"><label>Name</label><input id="authName" placeholder="Required for signup" /></div>
      <div class="field"><label>Email</label><input id="authEmail" type="email" /></div>
      <div class="field"><label>Password</label><div class="password-wrap"><input id="authPassword" type="password" /><button class="password-toggle" type="button" onclick="togglePassword()">Show</button></div></div>
      <div class="actions"><button class="primary" onclick="authSubmit('login')">Login</button><button class="secondary" onclick="authSubmit('signup')">Sign up</button></div>
      <p id="authError" class="muted"></p>
    </section>
  </main>`;

const authSubmit = async (mode) => {
  const body = {
    name: document.querySelector("#authName").value,
    email: document.querySelector("#authEmail").value,
    password: document.querySelector("#authPassword").value,
  };
  try {
    setUser(await api(`/api/auth/${mode}`, { method: "POST", body: JSON.stringify(body) }));
    await setView("discover");
  } catch (error) {
    document.querySelector("#authError").textContent = error.message;
  }
};

const togglePassword = () => {
  const input = document.querySelector("#authPassword");
  const button = document.querySelector(".password-toggle");
  const showing = input.type === "text";
  input.type = showing ? "password" : "text";
  button.textContent = showing ? "Show" : "Hide";
};

const savedView = () => {
  if (!state.user) return auth();
  if (!state.saved) return `<main class="layout"><div class="empty">Loading saved items...</div></main>`;
  return `
    <main class="layout">
      <h1>Saved decisions</h1>
      <section class="section"><h2>Saved colleges</h2><div class="college-grid">${state.saved.colleges.map(collegeCard).join("") || `<div class="empty">No saved colleges yet.</div>`}</div></section>
      <section class="section"><h2>Saved comparisons</h2>${state.saved.comparisons.map((c) => `<div class="panel card-body"><strong>${c.collegeIds.join(" vs ")}</strong><p class="muted">${c.createdAt}</p></div>`).join("") || `<div class="empty">No saved comparisons yet.</div>`}</section>
    </main>`;
};

const render = () => {
  const views = { discover, detail, compare: compareView, predictor, auth, saved: savedView };
  app.innerHTML = nav() + (views[state.view] || discover)();
};

(async function init() {
  try {
    await loadOptions();
    await loadColleges();
    render();
  } catch (error) {
    app.innerHTML = `<main class="layout"><div class="error">${error.message}</div></main>`;
  }
})();
