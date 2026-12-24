"use strict";

const S = window.STRINGS;
const $ = (sel) => document.querySelector(sel);

const state = {
  activeTab: "search",
  docs: { page: 1, pageSize: 50, sort: "document_date", order: "desc", status: "", q: "" },
  docsTimer: null,
  uploads: [], // {key, name, status, id?, doc?, message?, existingId?}
};

// ---------------------------------------------------------------------------
// Helpers

function t(path, vars) {
  let s = path.split(".").reduce((o, k) => (o ? o[k] : undefined), S);
  if (typeof s !== "string") return path;
  if (vars) for (const [k, v] of Object.entries(vars)) s = s.replaceAll(`{${k}}`, v);
  return s;
}

function el(tag, attrs = {}, ...children) {
  const node = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (v === undefined || v === null || v === false) continue;
    if (k === "class") node.className = v;
    else if (k === "text") node.textContent = v;
    else if (k.startsWith("on")) node.addEventListener(k.slice(2), v);
    else node.setAttribute(k, v === true ? "" : v);
  }
  for (const c of children.flat()) {
    if (c === null || c === undefined || c === false) continue;
    node.append(c instanceof Node ? c : document.createTextNode(String(c)));
  }
  return node;
}

function applyStrings(root = document) {
  root.querySelectorAll("[data-i18n]").forEach((n) => (n.textContent = t(n.dataset.i18n)));
  root.querySelectorAll("[data-i18n-title]").forEach((n) => (n.title = t(n.dataset.i18nTitle)));
  root.querySelectorAll("[data-i18n-placeholder]").forEach((n) => (n.placeholder = t(n.dataset.i18nPlaceholder)));
  document.title = S.appName;
}

function fmtDate(iso) {
  if (!iso) return "–";
  const m = /^(\d{4})-(\d{2})-(\d{2})/.exec(iso);
  return m ? `${m[3]}.${m[2]}.${m[1]}` : iso;
}

// Romanian: "1 document", "5 documente", "20 de documente" (from 20 up, except 101–119 etc.).
function countDocuments(n) {
  if (n === 1) return S.search.documentOne;
  const rest = n % 100;
  return n >= 20 && (rest === 0 || rest >= 20) ? t("search.documentManyDe", { n }) : t("search.documentMany", { n });
}

function show(node, visible) {
  node.hidden = !visible;
}

function showError(node, message) {
  node.textContent = message || "";
  show(node, Boolean(message));
}

class ApiError extends Error {}

async function api(method, path, body) {
  const opts = { method, credentials: "same-origin", headers: {} };
  if (body instanceof FormData) opts.body = body;
  else if (body !== undefined) {
    opts.headers["Content-Type"] = "application/json";
    opts.body = JSON.stringify(body);
  }
  let res;
  try {
    res = await fetch(path, opts);
  } catch {
    throw new ApiError(S.errors.network);
  }
  const data = await res.json().catch(() => null);
  if (!res.ok) throw new ApiError((data && data.error && data.error.message) || S.errors.generic);
  return data;
}

// ---------------------------------------------------------------------------
// Start

function showStartError(message) {
  show($("#app"), false);
  show($("#start-screen"), true);
  $("#start-error").textContent = message || S.errors.network;
}

async function startApp() {
  const info = await api("GET", "/api/session");
  $("#app-version").textContent = t("settings.version", { version: info.version });
  $("#version-badge").textContent = t("versionShort", { version: info.version });
  $("#add-limits").textContent = S.add.limits;
  const status = $("#filter-status");
  status.replaceChildren(el("option", { value: "", text: S.docs.allStatuses }));
  for (const s of ["ready", "queued", "processing", "failed"]) status.append(el("option", { value: s, text: S.status[s] }));
  show($("#start-screen"), false);
  show($("#app"), true);
  switchTab(state.activeTab);
  loadSearchModels();
  loadArchive();
  watchSearchModel();
  if (info.desktop) {
    show($("#updates"), true);
    loadUpdates();
  }
}

function renderUpdates(u) {
  $("#updates-automatic").checked = u.automatic;
  const parts = [];
  if (u.checking) parts.push(S.updates.checking);
  else if (u.ready) parts.push(t("updates.ready", { version: u.ready }));
  else if (u.last_check && !u.error) parts.push(t("updates.upToDate", { version: u.version }));
  parts.push(u.last_check ? t("updates.lastCheck", { when: fmtDate(u.last_check) }) : S.updates.never);
  $("#updates-status").textContent = parts.join(" ");
  showError($("#updates-error"), u.error || "");
}

async function loadUpdates() {
  try {
    renderUpdates(await api("GET", "/api/updates"));
  } catch (err) {
    showError($("#updates-error"), err.message);
  }
}

$("#updates-automatic").addEventListener("change", async (e) => {
  try {
    renderUpdates(await api("POST", "/api/updates/automatic", { on: e.target.checked }));
  } catch (err) {
    showError($("#updates-error"), err.message);
  }
});

$("#updates-check").addEventListener("click", async (e) => {
  const button = e.currentTarget;
  button.disabled = true;
  $("#updates-status").textContent = S.updates.checking;
  try {
    renderUpdates(await api("POST", "/api/updates/check"));
  } catch (err) {
    showError($("#updates-error"), err.message);
  } finally {
    button.disabled = false;
  }
});

$("#diagnostics-copy").addEventListener("click", async (e) => {
  const button = e.currentTarget, message = $("#diagnostics-message"), box = $("#diagnostics-text");
  button.disabled = true;
  message.hidden = true;
  try {
    const res = await fetch("/api/diagnostics", { credentials: "same-origin" }).catch(() => null);
    if (!res || !res.ok) throw new ApiError(res ? S.errors.generic : S.errors.network);
    const text = await res.text();
    try {
      await navigator.clipboard.writeText(text);
      box.hidden = true;
      message.textContent = S.diagnostics.copied;
    } catch {
      box.value = text;
      box.hidden = false;
      box.select();
      message.textContent = S.diagnostics.manual;
    }
    message.className = "small";
    message.hidden = false;
  } catch (err) {
    message.className = "error small";
    showError(message, err.message);
  } finally {
    button.disabled = false;
  }
});

function fmtSize(bytes) {
  return bytes >= 1e9 ? `${(bytes / 1e9).toFixed(1).replace(".", ",")} GB` : `${Math.round(bytes / 1e6)} MB`;
}

// First start of the desktop program: the search model is downloaded once (about 1 GB),
// and the language model right after. Watched for the first minute even when nothing is
// downloading yet, since the desktop program starts the language model's download itself.
const watchStarted = Date.now();
async function watchSearchModel() {
  let health, m;
  try {
    health = await api("GET", "/api/health");
    m = health.search_model;
  } catch {
    setTimeout(watchSearchModel, 5000);
    return;
  }
  const banner = $("#model-banner");
  const llm = health.llm_download;
  if ((!m || m.state === "ready") && !llm) {
    show(banner, false);
    if (Date.now() - watchStarted < 60000) setTimeout(watchSearchModel, 5000);
    return;
  }
  let text = {
    downloading: m && m.total ? t("model.downloading", { done: fmtSize(m.done), total: fmtSize(m.total) }) : S.model.loading,
    loading: S.model.loading,
    error: S.model.error,
  }[m && m.state];
  if (!text && llm) text = t("model.llm", { model: llm.model, percent: llm.percent === null ? "…" : `${llm.percent}%` });
  banner.textContent = text || "";
  show(banner, Boolean(text));
  setTimeout(watchSearchModel, m && m.state === "downloading" ? 1500 : 5000);
}

$("#start-retry").addEventListener("click", () => {
  startApp().catch((err) => showStartError(err.message));
});

// ---------------------------------------------------------------------------
// Tabs

function switchTab(name) {
  state.activeTab = name;
  document.querySelectorAll("[data-tab]").forEach((b) => b.setAttribute("aria-selected", String(b.dataset.tab === name)));
  for (const tab of ["search", "add", "all", "settings"]) show($(`#tab-${tab}`), tab === name);
  if (name === "settings") {
    loadSettings();
    loadArchive();
  }
  if (name === "all") {
    loadDocs();
    syncArchive()
      .then((r) => { if (r.added || r.updated || r.removed) loadDocs(); })
      .catch(() => {});
  } else stopDocsTimer();
  if (name === "search") {
    $("#search-input").focus();
    loadSearchModels();
  }
}

document.querySelectorAll("[data-tab]").forEach((b) => b.addEventListener("click", () => switchTab(b.dataset.tab)));

// ---------------------------------------------------------------------------
// Edit details dialog (used from search results)

let editTarget = null;

function openEditDialog(doc, onSaved) {
  editTarget = { doc, onSaved };
  $("#edit-title").value = doc.title || "";
  $("#edit-date").value = doc.document_date || "";
  showError($("#edit-error"), "");
  $("#edit-dialog").showModal();
}

$("#edit-cancel").addEventListener("click", () => $("#edit-dialog").close());

$("#edit-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  if (!editTarget) return;
  const changes = { title: $("#edit-title").value };
  const date = $("#edit-date").value;
  if (date !== (editTarget.doc.document_date || "")) changes.document_date = date || null;
  try {
    const updated = await api("PATCH", `/api/documents/${editTarget.doc.id || editTarget.doc.document_id}`, changes);
    $("#edit-dialog").close();
    editTarget.onSaved(updated);
  } catch (err) {
    showError($("#edit-error"), err.message);
  }
});

// Inline editor (used in the Add files list and the All documents table)
function inlineEditor(doc, onSaved, onCancel) {
  const title = el("input", { value: doc.title || "", "aria-label": S.edit.title, class: "grow" });
  const date = el("input", { type: "date", value: doc.document_date || "", "aria-label": S.edit.date });
  const error = el("span", { class: "error", hidden: true });
  const save = el("button", { class: "primary small", type: "button", text: S.docs.save });
  const cancel = el("button", { class: "small", type: "button", text: S.docs.cancel, onclick: onCancel });
  save.addEventListener("click", async () => {
    const changes = { title: title.value };
    if (date.value !== (doc.document_date || "")) changes.document_date = date.value || null;
    save.disabled = true;
    try {
      onSaved(await api("PATCH", `/api/documents/${doc.id}`, changes));
    } catch (err) {
      showError(error, err.message);
      save.disabled = false;
    }
  });
  return { title, date, save, cancel, error };
}

// ---------------------------------------------------------------------------
// Search

const viewer = { frame: $("#viewer-frame") };

function openInViewer(item) {
  document.querySelectorAll(".card.selected").forEach((c) => c.classList.remove("selected"));
  const card = document.querySelector(`.card[data-id="${CSS.escape(item.document_id)}"]`);
  if (card) card.classList.add("selected");
  show($("#viewer-empty"), false);
  show($("#viewer-bar"), true);
  show(viewer.frame, true);
  $("#viewer-title").textContent = item.title;
  $("#viewer-newtab").href = item.view_url;
  $("#viewer-download").href = `/files/${item.document_id}/original`;
  // Changing only the #page fragment does not reload the PDF viewer, so blank it first.
  viewer.frame.src = "about:blank";
  setTimeout(() => (viewer.frame.src = item.view_url), 30);
}

function resetViewer() {
  viewer.frame.src = "about:blank";
  show(viewer.frame, false);
  show($("#viewer-bar"), false);
  show($("#viewer-empty"), true);
}

function resultCard(item, related) {
  const meta = el(
    "div",
    { class: "meta" },
    el("span", { text: fmtDate(item.document_date) }),
    el("span", { text: t("search.page", { n: item.page }) })
  );
  const titleNode = el("h3", { text: item.title });
  const reasonNode = item.reason ? el("p", { class: "reason", text: item.reason }) : null;
  const card = el(
    "article",
    { class: `card${related ? " related" : ""}`, "data-id": item.document_id, tabindex: "0" },
    titleNode,
    meta,
    reasonNode,
    el(
      "div",
      { class: "actions" },
      el("a", { href: item.view_url, target: "_blank", rel: "noopener", text: S.search.openNewTab, onclick: (e) => e.stopPropagation() }),
      el("button", {
        class: "link",
        type: "button",
        text: S.search.edit,
        onclick: (e) => {
          e.stopPropagation();
          openEditDialog({ ...item, id: item.document_id }, (doc) => {
            item.title = doc.title;
            item.document_date = doc.document_date;
            card.replaceWith(resultCard(item, related));
          });
        },
      })
    )
  );
  card.addEventListener("click", () => openInViewer(item));
  card.addEventListener("keydown", (e) => {
    if (e.key === "Enter") openInViewer(item);
  });
  return card;
}

function renderResults(data) {
  const box = $("#results");
  box.replaceChildren();
  const total = data.results.length + data.possibly_related.length;
  const secs = (data.took_ms / 1000).toFixed(1);
  const used = data.model && data.model.provider !== "off" ? data.model.model : null;
  const n = countDocuments(total);
  box.append(el("p", { class: "muted small", text: used ? t("search.tookWith", { n, s: secs, model: used }) : t("search.took", { n, s: secs }) }));
  if (data.notice === "not_judged") box.append(el("p", { class: "notice", text: S.search.notJudged }));
  if (data.notice === "llm_off") box.append(el("p", { class: "notice", text: S.search.llmOff }));

  if (data.results.length) {
    box.append(el("h2", { class: "group", text: S.search.matches }));
    data.results.forEach((r) => box.append(resultCard(r, false)));
  } else {
    box.append(el("p", { class: "empty", text: data.notice === "no_candidates" ? S.search.noCandidates : S.search.noMatches }));
  }
  if (data.possibly_related.length) {
    box.append(el("h2", { class: "group divider", text: S.search.possiblyRelated }));
    data.possibly_related.forEach((r) => box.append(resultCard(r, true)));
  }

  // The newest match opens straight away. If the model could not judge, open the closest one.
  const unjudged = data.notice === "not_judged" || data.notice === "llm_off";
  const first = data.results[0] || (unjudged ? data.possibly_related[0] : null);
  if (first) openInViewer(first);
  else resetViewer();
}

$("#search-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const query = $("#search-input").value.trim();
  if (!query) return;
  const input = $("#search-input");
  const button = $("#search-button");
  input.disabled = button.disabled = $("#search-model").disabled = true;
  button.textContent = S.search.searching;
  show($("#search-spinner"), true);
  showError($("#search-error"), "");
  try {
    renderResults(await api("POST", "/api/search", { query, model: chosenSearchModel() }));
  } catch (err) {
    showError($("#search-error"), err.message);
  } finally {
    input.disabled = button.disabled = $("#search-model").disabled = false;
    button.textContent = S.search.submit;
    show($("#search-spinner"), false);
    input.focus();
  }
});

// ---------------------------------------------------------------------------
// Model for this search (the default comes from Settings; the last choice is remembered)

const MODEL_KEY = "notary-finder.search-model";

function modelKey(m) {
  return `${m.provider}|${m.model || ""}`;
}

function chosenSearchModel() {
  const value = $("#search-model").value;
  if (!value) return null; // list not loaded: the server uses the default
  const [provider, ...rest] = value.split("|");
  return { provider, model: rest.join("|") };
}

async function loadSearchModels() {
  let data;
  try {
    data = await api("GET", "/api/search/models");
  } catch {
    return; // the search still works with the default model
  }
  const select = $("#search-model");
  const previous = select.value || localStorage.getItem(MODEL_KEY);
  const defaultKey = modelKey(data.default);
  select.replaceChildren();
  for (const m of data.options) {
    let label =
      m.provider === "local" ? t("search.modelLocal", { model: m.model })
      : m.provider === "online" ? t("search.modelOnline", { service: m.service, model: m.model })
      : S.search.modelOff;
    if (m.provider === "local" && !data.local_running) label = t("search.modelNotRunning", { label });
    if (modelKey(m) === defaultKey) label = t("search.modelDefault", { label });
    select.append(el("option", { value: modelKey(m), text: label }));
  }
  const keys = data.options.map(modelKey);
  select.value = keys.includes(previous) ? previous : keys.includes(defaultKey) ? defaultKey : keys[0];
}

$("#search-model").addEventListener("change", (e) => localStorage.setItem(MODEL_KEY, e.target.value));

// ---------------------------------------------------------------------------
// Add files

let uploadKey = 0;
const ACCEPTED = /\.(pdf|docx|jpe?g|png)$/i;

function renderUploads() {
  const list = $("#upload-list");
  list.replaceChildren(...state.uploads.map(uploadRow));
  show($("#upload-empty"), state.uploads.length === 0);
}

function uploadRow(u) {
  const statusKey = u.status;
  const li = el("li", { class: `upload ${statusKey}` });
  const head = el(
    "div",
    { class: "upload-head" },
    el("span", { class: "name", text: u.name }),
    el("span", { class: `badge ${statusKey}`, text: S.status[statusKey] || statusKey }),
    ["queued", "processing", "uploading"].includes(statusKey) ? el("span", { class: "spinner small" }) : null
  );
  li.append(head);

  if (u.note) li.append(el("p", { class: "muted small", text: u.note }));
  if (statusKey === "ready" && u.doc && u.doc.details === "pending") li.append(el("p", { class: "muted small", text: S.docs.detailsPending }));
  if (u.message) li.append(el("p", { class: statusKey === "ready" ? "note" : "error", text: u.message }));
  if (u.existingId) {
    li.append(el("a", { href: `/files/${u.existingId}/view`, target: "_blank", rel: "noopener", text: S.add.showExisting }));
  }
  if (u.duplicate && statusKey === "refused" && u.file) {
    li.append(
      el(
        "div",
        { class: "duplicate-actions" },
        el("button", { type: "button", class: "small", text: S.add.keepBoth, title: S.add.keepBothHelp, onclick: () => resolveDuplicate(u, "keep") }),
        el("button", { type: "button", class: "small danger", text: S.add.replace, title: S.add.replaceHelp, onclick: () => resolveDuplicate(u, "replace") }),
        el("button", { type: "button", class: "small", text: S.add.discard, title: S.add.discardHelp, onclick: () => discardUpload(u) })
      )
    );
  }
  if (statusKey === "failed" && u.id) {
    li.append(el("button", { class: "small", type: "button", text: S.add.retry, onclick: () => retryUpload(u) }));
  }
  if (statusKey === "ready" && u.doc) {
    if (u.editing) {
      const ed = inlineEditor(
        u.doc,
        (doc) => {
          u.doc = doc;
          u.editing = false;
          renderUploads();
        },
        () => {
          u.editing = false;
          renderUploads();
        }
      );
      li.append(el("div", { class: "inline-edit" }, ed.title, ed.date, ed.save, ed.cancel, ed.error));
    } else {
      li.append(
        el(
          "div",
          { class: "upload-meta" },
          el("strong", { text: u.doc.title }),
          el("span", { text: fmtDate(u.doc.document_date), title: S.docs.dateFrom[u.doc.date_source] || "" }),
          el("button", { class: "link", type: "button", text: S.add.edit, onclick: () => { u.editing = true; renderUploads(); } }),
          el("a", { href: u.doc.view_url, target: "_blank", rel: "noopener", text: S.docs.open })
        )
      );
    }
  }
  return li;
}

const GROUP_FILES = 20;
const GROUP_BYTES = 200 * 1024 * 1024;

function groupsForUpload(items) {
  const groups = [];
  let group = [];
  let bytes = 0;
  for (const item of items) {
    if (group.length && (group.length >= GROUP_FILES || bytes + item.file.size > GROUP_BYTES)) {
      groups.push(group);
      group = [];
      bytes = 0;
    }
    group.push(item);
    bytes += item.file.size;
  }
  if (group.length) groups.push(group);
  return groups;
}

async function uploadFiles(fileList) {
  const files = Array.from(fileList);
  const toSend = [];
  for (const file of files) {
    const u = { key: ++uploadKey, name: file.name, status: "uploading" };
    if (!ACCEPTED.test(file.name)) Object.assign(u, { status: "refused", message: S.add.unsupported });
    else toSend.push({ file, u });
    state.uploads.unshift(u);
  }
  renderUploads();

  // Any number of files of any size can be added. They are sent in groups only so that
  // progress shows early and one failed request does not take a whole selection with it.
  for (const batch of groupsForUpload(toSend)) {
    const form = new FormData();
    batch.forEach(({ file }) => form.append("files[]", file, file.name));
    try {
      const data = await api("POST", "/api/documents", form);
      data.results.forEach((r, idx) => {
        const u = batch[idx].u;
        if (r.id) {
          Object.assign(u, { id: r.id, status: r.status });
          pollUpload(u);
        } else {
          Object.assign(u, {
            status: "refused",
            message: r.message || S.errors.generic,
            existingId: r.existing_id,
            duplicate: r.error === "duplicate",
            file: r.error === "duplicate" ? batch[idx].file : null, // kept so staff can still add it
          });
        }
      });
    } catch (err) {
      batch.forEach(({ u }) => Object.assign(u, { status: "refused", message: err.message }));
    }
    renderUploads();
  }
}

// A file that is already in the archive: add it anyway, replace the existing one, or drop it.
async function resolveDuplicate(u, mode) {
  if (mode === "replace" && !confirm(t("add.confirmReplace", { name: u.name }))) return;
  const form = new FormData();
  form.append("files[]", u.file, u.name);
  form.append("on_duplicate", mode);
  if (mode === "replace") form.append("replace_id", u.existingId);
  const before = { status: u.status, message: u.message };
  Object.assign(u, { status: "uploading", message: "" });
  renderUploads();
  try {
    const r = (await api("POST", "/api/documents", form)).results[0];
    if (r.id) {
      Object.assign(u, {
        id: r.id,
        status: r.status,
        duplicate: false,
        existingId: null,
        file: null,
        note: mode === "replace" ? S.add.replaced : S.add.keptBoth,
      });
      pollUpload(u);
    } else {
      Object.assign(u, { status: "refused", message: r.message || S.errors.generic });
    }
  } catch (err) {
    // Nothing changed on the server: show the choice again with the reason.
    Object.assign(u, before, { message: err.message });
  }
  renderUploads();
}

function discardUpload(u) {
  state.uploads = state.uploads.filter((x) => x !== u);
  renderUploads();
}

function pollUpload(u) {
  const tick = async () => {
    try {
      const doc = await api("GET", `/api/documents/${u.id}`);
      u.status = doc.status;
      u.doc = doc;
      u.message = doc.error || "";
      renderUploads();
      // Ready (searchable) comes first; the model's details can follow a little later.
      if ((doc.status === "ready" && doc.details !== "pending") || doc.status === "failed") return;
    } catch {
      /* server busy or restarting: try again */
    }
    setTimeout(tick, 2000);
  };
  setTimeout(tick, 2000);
}

async function retryUpload(u) {
  try {
    const doc = await api("POST", `/api/documents/${u.id}/retry`);
    Object.assign(u, { status: doc.status, message: "", doc });
    renderUploads();
    pollUpload(u);
  } catch (err) {
    u.message = err.message;
    renderUploads();
  }
}

const dropzone = $("#dropzone");
["dragenter", "dragover"].forEach((ev) =>
  dropzone.addEventListener(ev, (e) => {
    e.preventDefault();
    dropzone.classList.add("over");
  })
);
["dragleave", "drop"].forEach((ev) => dropzone.addEventListener(ev, () => dropzone.classList.remove("over")));
dropzone.addEventListener("drop", (e) => {
  e.preventDefault();
  if (e.dataTransfer && e.dataTransfer.files.length) uploadFiles(e.dataTransfer.files);
});
$("#file-input").addEventListener("change", (e) => {
  uploadFiles(e.target.files);
  e.target.value = "";
});
$("#add-clear").addEventListener("click", () => {
  state.uploads = state.uploads.filter((u) => !["ready", "refused"].includes(u.status));
  renderUploads();
});
// Keep the browser from opening files dropped outside the drop zone.
window.addEventListener("dragover", (e) => e.preventDefault());
window.addEventListener("drop", (e) => e.preventDefault());

// ---------------------------------------------------------------------------
// All documents

function stopDocsTimer() {
  if (state.docsTimer) clearTimeout(state.docsTimer);
  state.docsTimer = null;
}

function docsParams() {
  const d = state.docs;
  const params = new URLSearchParams({ page: d.page, page_size: d.pageSize, sort: d.sort, order: d.order });
  if (d.status) params.set("status", d.status);
  if (d.q.trim()) params.set("q", d.q.trim());
  return params.toString();
}

async function loadDocs() {
  stopDocsTimer();
  const d = state.docs;
  const params = new URLSearchParams({ page: d.page, page_size: d.pageSize, sort: d.sort, order: d.order });
  if (d.status) params.set("status", d.status);
  if (d.q.trim()) params.set("q", d.q.trim());
  const asked = params.toString();
  try {
    const data = await api("GET", `/api/documents?${params}`);
    if (asked !== docsParams()) return; // the search changed meanwhile: a newer answer is coming
    showError($("#docs-error"), "");
    renderDocs(data);
    // Refresh while anything is still being processed.
    if (data.items.some((x) => x.status === "queued" || x.status === "processing" || x.details === "pending")) {
      state.docsTimer = setTimeout(() => state.activeTab === "all" && !document.querySelector("tr.editing") && loadDocs(), 4000);
    }
  } catch (err) {
    showError($("#docs-error"), err.message);
  }
}

function renderDocs(data) {
  const body = $("#docs-body");
  body.replaceChildren(...data.items.map(docRow));
  $("#docs-empty").textContent = state.docs.q.trim() || state.docs.status ? S.docs.noMatch : S.docs.empty;
  show($("#docs-empty"), data.total === 0);
  const from = data.total ? (data.page - 1) * data.page_size + 1 : 0;
  const to = Math.min(data.page * data.page_size, data.total);
  $("#docs-range").textContent = data.total ? t("docs.range", { from, to, total: data.total }) : "";
  $("#docs-prev").disabled = data.page <= 1;
  $("#docs-next").disabled = to >= data.total;
  document.querySelectorAll("th[data-sort]").forEach((th) => {
    th.classList.toggle("sorted", th.dataset.sort === state.docs.sort);
    th.dataset.order = th.dataset.sort === state.docs.sort ? state.docs.order : "";
  });
}

function docRow(doc) {
  const tr = el("tr", { "data-id": doc.id });
  const actions = el("td", { class: "row-actions" });
  const titleCell = el(
    "td",
    {},
    doc.status === "ready" ? el("a", { href: doc.view_url, target: "_blank", rel: "noopener", text: doc.title || doc.original_filename }) : el("span", { text: doc.title || doc.original_filename }),
    doc.error ? el("div", { class: doc.status === "failed" ? "error small" : "note small", text: doc.error }) : null,
    doc.status === "ready" && doc.details === "pending" ? el("div", { class: "muted small", text: S.docs.detailsPending }) : null
  );
  tr.append(
    titleCell,
    el("td", { text: fmtDate(doc.document_date), title: S.docs.dateFrom[doc.date_source] || "" }),
    el("td", { text: fmtDate(doc.uploaded_at) }),
    el("td", {}, el("span", { class: `badge ${doc.status}`, text: S.status[doc.status] || doc.status })),
    actions
  );

  const buttons = [
    el("button", { class: "link", type: "button", text: S.docs.edit, onclick: () => editRow(tr, doc) }),
    doc.can_retry
      ? el("button", {
          class: "link",
          type: "button",
          text: S.docs.retry,
          onclick: async () => {
            try {
              await api("POST", `/api/documents/${doc.id}/retry`);
              loadDocs();
            } catch (err) {
              showError($("#docs-error"), err.message);
            }
          },
        })
      : null,
    doc.status === "ready" && doc.details !== "pending"
      ? el("button", {
          class: "link",
          type: "button",
          text: S.docs.redo,
          title: S.docs.redoTitle,
          onclick: async () => {
            try {
              await api("POST", `/api/documents/${doc.id}/details`);
              loadDocs();
            } catch (err) {
              showError($("#docs-error"), err.message);
            }
          },
        })
      : null,
    el("button", {
      class: "link danger",
      type: "button",
      text: S.docs.delete,
      onclick: async () => {
        if (!confirm(t("docs.confirmDelete", { title: doc.title || doc.original_filename }))) return;
        try {
          await api("DELETE", `/api/documents/${doc.id}`);
          loadDocs();
        } catch (err) {
          showError($("#docs-error"), err.message);
        }
      },
    }),
  ];
  actions.append(...buttons.filter(Boolean));
  return tr;
}

function editRow(tr, doc) {
  stopDocsTimer();
  const ed = inlineEditor(
    doc,
    () => loadDocs(),
    () => tr.replaceWith(docRow(doc))
  );
  const editing = el(
    "tr",
    { class: "editing" },
    el("td", {}, ed.title, ed.error),
    el("td", {}, ed.type),
    el("td", {}, ed.date),
    el("td", { text: fmtDate(doc.uploaded_at) }),
    el("td", {}, el("span", { class: `badge ${doc.status}`, text: S.status[doc.status] || doc.status })),
    el("td", { class: "row-actions" }, ed.save, ed.cancel)
  );
  tr.replaceWith(editing);
  ed.title.focus();
}

document.querySelectorAll("th[data-sort]").forEach((th) =>
  th.addEventListener("click", () => {
    const d = state.docs;
    if (d.sort === th.dataset.sort) d.order = d.order === "asc" ? "desc" : "asc";
    else {
      d.sort = th.dataset.sort;
      d.order = ["document_date", "uploaded_at"].includes(d.sort) ? "desc" : "asc";
    }
    d.page = 1;
    loadDocs();
  })
);
$("#filter-status").addEventListener("change", (e) => { state.docs.status = e.target.value; state.docs.page = 1; loadDocs(); });
let docsSearchTimer = null;
$("#docs-search").addEventListener("input", (e) => {
  clearTimeout(docsSearchTimer);
  docsSearchTimer = setTimeout(() => {
    state.docs.q = e.target.value;
    state.docs.page = 1;
    loadDocs();
  }, 250);
});
$("#docs-redo-all").addEventListener("click", async () => {
  if (!confirm(S.docs.confirmRedoAll)) return;
  const message = $("#docs-message");
  try {
    const r = await api("POST", "/api/documents/details");
    showError($("#docs-error"), "");
    message.textContent = r.queued ? t("docs.redoQueued", { count: r.queued }) : S.docs.redoNone;
    show(message, true);
    loadDocs();
  } catch (err) {
    show(message, false);
    showError($("#docs-error"), err.message);
  }
});
$("#docs-retry-failed").addEventListener("click", async (e) => {
  const button = e.currentTarget, message = $("#docs-message");
  button.disabled = true;
  try {
    const r = await api("POST", "/api/documents/retry-failed");
    showError($("#docs-error"), "");
    message.textContent = r.files || r.details ? t("docs.retryQueued", r) : S.docs.retryNone;
    show(message, true);
    loadDocs();
  } catch (err) {
    show(message, false);
    showError($("#docs-error"), err.message);
  } finally {
    button.disabled = false;
  }
});
$("#docs-prev").addEventListener("click", () => { state.docs.page -= 1; loadDocs(); });
$("#docs-next").addEventListener("click", () => { state.docs.page += 1; loadDocs(); });

// ---------------------------------------------------------------------------
// Archive folder

const archiveState = { status: null, browse: null };

function archiveMessage(text, isError) {
  const node = $("#archive-message");
  node.textContent = text || "";
  node.classList.toggle("error", Boolean(isError));
  show(node, Boolean(text));
}

function renderArchive(status) {
  archiveState.status = status;
  const loc = status.location;
  const badge = $("#archive-badge");
  badge.textContent = status.open && loc ? loc.name : S.archive.notOpen;
  badge.classList.toggle("warn", !status.open);
  show(badge, true);
  $("#archive-name").textContent = loc ? loc.name : S.archive.notOpen;
  $("#archive-where").textContent = loc ? loc.display : "";
  const parts = [t("archive.count", { count: countDocuments(status.documents) })];
  if (status.pending) parts.push(t("archive.pending", { n: status.pending }));
  $("#archive-count").textContent = status.open ? parts.join(" · ") : "";
  showError($("#archive-error"), status.open ? "" : status.error);
  $("#archive-import").disabled = !status.open;
}

async function loadArchive() {
  try {
    renderArchive(await api("GET", "/api/archive"));
  } catch (err) {
    showError($("#archive-error"), err.message);
  }
}

// Other computers' changes: the server reads them every minute; this asks it now.
async function syncArchive() {
  const r = await api("POST", "/api/archive/sync");
  renderArchive(r);
  return r;
}

$("#archive-badge").addEventListener("click", () => switchTab("settings"));

$("#archive-sync").addEventListener("click", async (e) => {
  e.currentTarget.disabled = true;
  const button = e.currentTarget;
  archiveMessage(S.archive.syncing);
  try {
    archiveMessage(t("archive.synced", await syncArchive()));
  } catch (err) {
    archiveMessage(err.message, true);
  } finally {
    button.disabled = false;
  }
});

$("#archive-import").addEventListener("click", async (e) => {
  if (!confirm(S.archive.importConfirm)) return;
  const button = e.currentTarget;
  button.disabled = true;
  archiveMessage(S.archive.importing);
  try {
    const r = await api("POST", "/api/archive/import");
    archiveMessage(t("archive.imported", { found: r.found, added: r.added, duplicates: r.duplicates.length, refused: r.refused.length }));
    loadArchive();
  } catch (err) {
    archiveMessage(err.message, true);
  } finally {
    button.disabled = false;
  }
});

// The folder chooser lists folders on the server's side: this computer's archive
// location and, when configured, the NAS share.
async function browseFolders(root, path) {
  showError($("#picker-error"), "");
  try {
    renderPicker(await api("GET", `/api/archive/browse?root=${root}&path=${encodeURIComponent(path)}`));
  } catch (err) {
    showError($("#picker-error"), err.message);
  }
}

function childPath(data, name) {
  return data.path ? `${data.path}/${name}` : name;
}

function renderPicker(data) {
  archiveState.browse = data;
  $("#picker-roots").replaceChildren(
    ...data.roots.map((r) =>
      el("button", {
        type: "button",
        role: "tab",
        "aria-selected": String(r.index === data.root),
        class: r.available ? "" : "unavailable",
        text: r.available ? r.label : `${r.label} (${S.archive.unavailable})`,
        onclick: () => browseFolders(r.index, ""),
      })
    ),
    archiveState.status && archiveState.status.can_add_locations
      ? el("button", {
          type: "button",
          class: "add",
          text: S.archive.addLocation,
          onclick: () => {
            const box = $("#picker-add-location");
            show(box, box.hidden);
            if (!box.hidden) $("#location-path").focus();
          },
        })
      : ""
  );
  const root = data.roots.find((r) => r.index === data.root);
  $("#picker-location").replaceChildren(
    data.parent !== null
      ? el("button", { type: "button", class: "link", text: `↑ ${S.archive.up}`, onclick: () => browseFolders(data.root, data.parent) })
      : "",
    el("strong", { text: data.location.display }),
    data.is_archive ? el("span", { class: "badge ready", text: data.is_current ? S.archive.isCurrent : S.archive.isArchive }) : "",
    root && root.removable && data.parent === null
      ? el("button", { type: "button", class: "link", text: S.archive.removeLocation, onclick: () => removeLocation(root) })
      : ""
  );
  const list = $("#picker-folders");
  list.replaceChildren(
    ...data.folders.map((f) =>
      el(
        "li",
        {},
        el(
          "button",
          { type: "button", class: "folder", onclick: () => browseFolders(data.root, childPath(data, f.name)) },
          el("span", { class: "folder-icon", "aria-hidden": "true" }),
          el("span", { text: f.name }),
          f.is_archive ? el("span", { class: "badge ready", text: S.archive.isArchive }) : ""
        )
      )
    )
  );
  if (!data.folders.length) list.append(el("li", { class: "muted small", text: S.archive.noFolders }));
  $("#picker-open").disabled = data.is_current;
}

$("#archive-change").addEventListener("click", () => {
  const picker = $("#archive-picker");
  if (!picker.hidden) {
    show(picker, false);
    return;
  }
  show(picker, true);
  // Start next to the open archive, where its sibling archives are.
  const loc = archiveState.status && archiveState.status.location;
  if (loc && loc.root !== null) {
    const parts = loc.path.split("/").filter(Boolean);
    parts.pop();
    browseFolders(loc.root, parts.join("/"));
  } else {
    browseFolders(0, "");
  }
});

$("#picker-cancel").addEventListener("click", () => show($("#archive-picker"), false));

async function addLocation() {
  const path = $("#location-path").value.trim();
  if (!path) return;
  const button = $("#location-save");
  button.disabled = true;
  showError($("#picker-error"), "");
  try {
    renderPicker(
      await api("POST", "/api/archive/locations", {
        path,
        label: $("#location-label").value.trim(),
        username: $("#location-user").value.trim(),
        password: $("#location-password").value,
      })
    );
    for (const id of ["#location-path", "#location-label", "#location-user", "#location-password"]) $(id).value = "";
    show($("#picker-add-location"), false);
  } catch (err) {
    showError($("#picker-error"), err.message);
  } finally {
    button.disabled = false;
  }
}

async function removeLocation(root) {
  if (!confirm(t("archive.removeConfirm", { label: root.label }))) return;
  try {
    renderPicker(await api("DELETE", `/api/archive/locations/${root.index}`));
  } catch (err) {
    showError($("#picker-error"), err.message);
  }
}

$("#location-save").addEventListener("click", addLocation);
$("#location-path").addEventListener("keydown", (e) => {
  if (e.key === "Enter") {
    e.preventDefault();
    addLocation();
  }
});

async function createFolder() {
  const name = $("#picker-new-name").value.trim();
  const b = archiveState.browse;
  if (!name || !b) return;
  try {
    renderPicker(await api("POST", "/api/archive/folders", { root: b.root, path: b.path, name }));
    $("#picker-new-name").value = "";
  } catch (err) {
    showError($("#picker-error"), err.message);
  }
}

$("#picker-create").addEventListener("click", createFolder);
$("#picker-new-name").addEventListener("keydown", (e) => {
  if (e.key === "Enter") {
    e.preventDefault();
    createFolder();
  }
});

$("#picker-open").addEventListener("click", async (e) => {
  const b = archiveState.browse;
  if (!b) return;
  if (!b.is_archive && !confirm(t("archive.confirmNew", { name: b.location.name }))) return;
  const button = e.currentTarget;
  button.disabled = true;
  try {
    const status = await api("POST", "/api/archive/open", { root: b.root, path: b.path });
    renderArchive(status);
    show($("#archive-picker"), false);
    archiveMessage(t("archive.opened", { name: status.location.name }));
    // What was on screen belonged to the previous archive.
    resetViewer();
    $("#results").replaceChildren(el("p", { class: "muted", text: S.search.hint }));
    state.uploads = [];
    renderUploads();
  } catch (err) {
    showError($("#picker-error"), err.message);
  } finally {
    button.disabled = false;
  }
});

// ---------------------------------------------------------------------------
// Settings: which language model to use

const settingsState = { data: null, pullTimer: null };

function settingsMessage(text, isError) {
  const node = $("#settings-message");
  node.textContent = text || "";
  node.className = "small " + (isError ? "error" : "ok");
  show(node, Boolean(text));
}

function selectedProvider() {
  const checked = document.querySelector("input[name=provider]:checked");
  return checked ? checked.value : "off";
}

function fillModelSelect(select, models, current, emptyText) {
  select.replaceChildren();
  const names = [...new Set([...(current ? [current] : []), ...models])];
  if (!names.length) select.append(el("option", { value: "", text: emptyText }));
  for (const name of names) select.append(el("option", { value: name, text: name, selected: name === current }));
}

function settingsForm() {
  return {
    provider: selectedProvider(),
    local_url: $("#local-url").value.trim(),
    local_model: $("#local-model").value,
    online_service: $("#online-service").value,
    online_api_key: $("#online-key").value.trim(),
  };
}

function showProviderGroups() {
  const provider = selectedProvider();
  show($("#settings-local"), provider === "local");
  show($("#settings-online"), provider === "online");
  const service = settingsState.data && settingsState.data.online_services[$("#online-service").value];
  show($("#online-key-optional"), Boolean(service && service.key_optional));
  const link = $("#online-key-link");
  show(link.parentElement, Boolean(service && service.key_url));
  if (service && service.key_url) link.href = service.key_url;
}

async function refreshLocalModels(quiet) {
  const current = $("#local-model").value || settingsState.data.llm.local_model;
  try {
    const data = await api("POST", "/api/settings/models", { provider: "local", local_url: $("#local-url").value.trim() });
    fillModelSelect($("#local-model"), data.models, current, S.settings.noModels);
    renderSuggestions(data.models);
  } catch (err) {
    fillModelSelect($("#local-model"), [], current, S.settings.noModels);
    renderSuggestions([]);
    if (!quiet) settingsMessage(err.message, true);
  }
}

function renderSuggestions(installed) {
  const list = $("#local-suggestions");
  list.replaceChildren();
  for (const s of settingsState.data.local_suggestions) {
    const have = installed.includes(s.name);
    list.append(
      el(
        "li",
        {},
        el("code", { text: s.name }),
        " ",
        el("span", { class: "muted", text: s.note }),
        " ",
        have
          ? el("span", { class: "badge ready", text: S.settings.installed })
          : el("button", { type: "button", class: "link", text: S.settings.download, onclick: () => pullModel(s.name) })
      )
    );
  }
}

async function pullModel(model) {
  settingsMessage("");
  try {
    await api("POST", "/api/settings/local/pull", { model, local_url: $("#local-url").value.trim() });
    watchPull();
  } catch (err) {
    settingsMessage(err.message, true);
  }
}

function watchPull() {
  clearTimeout(settingsState.pullTimer);
  const line = $("#local-pull");
  const tick = async () => {
    let p;
    try {
      p = await api("GET", "/api/settings/local/pull");
    } catch {
      return;
    }
    if (!p.model) return show(line, false);
    show(line, true);
    if (p.error) {
      line.className = "small error";
      line.textContent = p.error;
    } else if (p.running) {
      line.className = "small";
      line.textContent = t("settings.pulling", { model: p.model, status: p.status, percent: p.percent == null ? "" : `${p.percent}%` });
      settingsState.pullTimer = setTimeout(tick, 1500);
    } else {
      line.className = "small ok";
      line.textContent = t("settings.pulled", { model: p.model });
      refreshLocalModels(true);
    }
  };
  tick();
}

// The online model is picked by the app when the settings are saved (app/llm/pick.py).
function showOnlineModel(llm) {
  const model = llm.online_service === $("#online-service").value && llm.online_model.replace(/^models\//, "");
  $("#online-model").textContent = model ? t("settings.onlineModelNow", { model }) : S.settings.onlineModelAuto;
}

// Backup services: the next one takes over when one has no requests left (llm/base.py FallbackLLM).
function renderBackups() {
  const { llm, online_services } = settingsState.data;
  const list = $("#backup-list");
  list.replaceChildren();
  if (!llm.backups.length) list.append(el("li", { class: "muted", text: S.settings.backupNone }));
  for (const b of llm.backups) {
    list.append(el("li", {},
      t("settings.backupItem", { label: b.label, model: b.model.replace(/^models\//, "") || "?" }), " ",
      el("button", { type: "button", class: "link", text: S.settings.backupRemove, onclick: () => removeBackup(b.service) })));
  }
  const used = new Set([$("#online-service").value, ...llm.backups.map((b) => b.service)]);
  const select = $("#backup-service");
  select.replaceChildren();
  for (const [key, info] of Object.entries(online_services)) {
    if (!used.has(key)) select.append(el("option", { value: key, text: t(info.free ? "settings.free" : "settings.paid", { label: info.label }) }));
  }
  select.disabled = $("#backup-key").disabled = $("#backup-add").disabled = !select.options.length;
}

function backupMessage(text, isError) {
  const node = $("#backup-message");
  node.className = isError ? "small error" : "small ok";
  node.textContent = text || "";
  show(node, Boolean(text));
}

async function addBackup() {
  const button = $("#backup-add");
  button.disabled = true;
  backupMessage(S.settings.backupAdding, false);
  try {
    settingsState.data = await api("POST", "/api/settings/backups", { service: $("#backup-service").value, key: $("#backup-key").value.trim() });
    $("#backup-key").value = "";
    renderBackups();
    backupMessage(S.settings.backupAdded, false);
  } catch (err) {
    backupMessage(err.message, true);
  } finally {
    button.disabled = !$("#backup-service").options.length;
  }
}

async function removeBackup(service) {
  backupMessage("");
  try {
    settingsState.data = await api("DELETE", `/api/settings/backups/${encodeURIComponent(service)}`);
    renderBackups();
  } catch (err) {
    backupMessage(err.message, true);
  }
}

$("#backup-add").addEventListener("click", addBackup);
$("#backup-key").addEventListener("keydown", (e) => {
  if (e.key === "Enter") {
    e.preventDefault(); // not the Save button of the form
    addBackup();
  }
});

async function loadSettings() {
  settingsMessage("");
  try {
    settingsState.data = await api("GET", "/api/settings");
  } catch (err) {
    return settingsMessage(err.message, true);
  }
  const { llm, online_services } = settingsState.data;
  document.querySelectorAll("input[name=provider]").forEach((r) => (r.checked = r.value === llm.provider));
  $("#local-url").value = llm.local_url;
  fillModelSelect($("#local-model"), [], llm.local_model, S.settings.noModels);
  const service = $("#online-service");
  service.replaceChildren();
  for (const [key, info] of Object.entries(online_services)) {
    const label = t(info.free ? "settings.free" : "settings.paid", { label: info.label });
    service.append(el("option", { value: key, text: label, selected: key === llm.online_service }));
  }
  $("#online-key").value = "";
  $("#online-key").placeholder = llm.online_api_key_set ? S.settings.keySaved : "";
  showOnlineModel(llm);
  renderBackups();
  showProviderGroups();
  refreshLocalModels(true);
  watchPull();
}

document.querySelectorAll("input[name=provider]").forEach((r) => r.addEventListener("change", showProviderGroups));
$("#online-service").addEventListener("change", () => {
  showOnlineModel(settingsState.data.llm);
  renderBackups();
  showProviderGroups();
});
$("#local-refresh").addEventListener("click", () => { settingsMessage(""); refreshLocalModels(false); });

$("#settings-test").addEventListener("click", async (e) => {
  const button = e.currentTarget;
  button.disabled = true;
  settingsMessage(S.settings.testing);
  try {
    const r = await api("POST", "/api/settings/test", settingsForm());
    settingsMessage(t("settings.seconds", { message: r.message, s: r.seconds }), !r.ok);
  } catch (err) {
    settingsMessage(err.message, true);
  } finally {
    button.disabled = false;
  }
});

$("#settings-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const button = e.submitter;
  if (button) button.disabled = true;
  if (selectedProvider() === "online") settingsMessage(S.settings.picking);
  try {
    settingsState.data = await api("PUT", "/api/settings", settingsForm());
    showOnlineModel(settingsState.data.llm);
    renderBackups();
    localStorage.removeItem(MODEL_KEY); // a new default in Settings applies to searches again
    $("#search-model").value = "";
    loadSearchModels();
    $("#online-key").value = "";
    $("#online-key").placeholder = settingsState.data.llm.online_api_key_set ? S.settings.keySaved : "";
    settingsMessage(S.settings.saved, false);
  } catch (err) {
    settingsMessage(err.message, true);
  } finally {
    if (button) button.disabled = false;
  }
});

// ---------------------------------------------------------------------------
// Light / dark mode (theme.js applies the saved choice before the page is drawn)

const THEME_KEY = "notary-finder.theme";

function renderThemeButtons() {
  const dark = document.documentElement.dataset.theme === "dark";
  document.querySelectorAll(".theme-switch").forEach((b) => {
    b.title = S.theme.help;
    b.setAttribute("aria-checked", String(dark));
  });
}

document.querySelectorAll(".theme-switch").forEach((b) =>
  b.addEventListener("click", () => {
    const next = document.documentElement.dataset.theme === "dark" ? "light" : "dark";
    document.documentElement.dataset.theme = next;
    try {
      localStorage.setItem(THEME_KEY, next);
    } catch {
      /* private mode: the choice lasts until the page is closed */
    }
    renderThemeButtons();
  })
);

// ---------------------------------------------------------------------------
// Boot

applyStrings();
renderThemeButtons();
renderUploads();
startApp().catch((err) => showStartError(err.message));
