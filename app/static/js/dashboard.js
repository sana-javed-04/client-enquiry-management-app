/** Team dashboard (login required).
 *
 * - Summary count cards at the top (display only).
 * - Status filter buttons inside the filter box. Search and the service
 *   filter combine with the status buttons.
 * One API response returns the filtered list AND whole-inbox counts, so
 * cards, button badges and the list always agree. Filter state is kept in
 * the URL (?status=New&search=ali&service=...) so a view can be shared.
 */
import { api } from "./api.js";
import { showToast, statusBadge } from "./ui.js";
import { debounce, escapeHtml, formatDate } from "./utils.js";

const listEl = document.getElementById("enquiry-list");
const stateEl = document.getElementById("list-state");
const resultCountEl = document.getElementById("result-count");
const searchInput = document.getElementById("search");
const serviceSelect = document.getElementById("filter-service");
const clearBtn = document.getElementById("clear-filters");
const dialog = document.getElementById("detail-dialog");

const params = new URLSearchParams(location.search);
const state = {
  status: params.get("status") || "All",
  search: params.get("search") || "",
  service: params.get("service") || "",
  selectedId: null,
  lastTrigger: null,
};
searchInput.value = state.search;
serviceSelect.value = state.service;

/* ---------- rendering ---------- */

function renderSummary(summary) {
  const counts = { All: summary.total, ...summary.by_status };
  document.querySelectorAll("[data-count-for]").forEach((el) => {
    el.textContent = counts[el.dataset.countFor] ?? 0;
  });
  document.querySelectorAll("[data-badge-for]").forEach((el) => {
    el.textContent = counts[el.dataset.badgeFor] ?? 0;
  });
}

function renderActiveFilter() {
  document.querySelectorAll(".filter-btn").forEach((btn) => {
    const active = btn.dataset.filter === state.status;
    btn.classList.toggle("is-active", active);
    btn.setAttribute("aria-pressed", String(active));
  });
  clearBtn.hidden = !(state.search || state.service || state.status !== "All");
}

function itemHtml(enquiry) {
  return `
  <button type="button" class="enquiry-item" data-id="${enquiry.id}"
          aria-label="Open enquiry from ${escapeHtml(enquiry.name)}">
    <span class="enquiry-name">${escapeHtml(enquiry.name)}</span>
    ${statusBadge(enquiry.status)}
    <span class="enquiry-meta">
      ${escapeHtml(enquiry.service)} · ${formatDate(enquiry.created_at)} · ${escapeHtml(enquiry.email)}
    </span>
  </button>`;
}

function renderList({ items, showing, total }) {
  listEl.innerHTML = items.map(itemHtml).join("");
  if (total === 0) {
    stateEl.innerHTML = `<strong>No enquiries yet</strong>
      Enquiries sent from the public form will appear here.`;
    stateEl.hidden = false;
  } else if (items.length === 0) {
    stateEl.innerHTML = `<strong>No enquiries found</strong>
      Try a different search or filter.`;
    stateEl.hidden = false;
  } else {
    stateEl.hidden = true;
  }
  resultCountEl.textContent =
    showing === total ? `${total} shown` : `${showing} of ${total} shown`;
}

function renderError(message) {
  listEl.innerHTML = "";
  stateEl.innerHTML = `<strong>Could not load enquiries</strong>${escapeHtml(message)}
    <br><br><button type="button" class="btn btn-ghost" id="retry-btn">Try again</button>`;
  stateEl.hidden = false;
  document.getElementById("retry-btn")?.addEventListener("click", load);
}

/* ---------- data ---------- */

function syncUrl() {
  const next = new URLSearchParams();
  if (state.status !== "All") next.set("status", state.status);
  if (state.search) next.set("search", state.search);
  if (state.service) next.set("service", state.service);
  const query = next.toString();
  history.replaceState(null, "", query ? `?${query}` : location.pathname);
}

async function load() {
  renderActiveFilter();
  syncUrl();
  try {
    const { data } = await api.listEnquiries(state);
    state.status = data.filters.status; // server-normalised ("All" if unknown)
    renderSummary(data.summary);
    renderActiveFilter();
    renderList(data);
  } catch (error) {
    renderError(error.message);
  }
}

/* ---------- detail dialog ---------- */

async function openDetail(id, trigger) {
  state.selectedId = id;
  state.lastTrigger = trigger || null;
  try {
    const { data: enquiry } = await api.getEnquiry(id);
    document.getElementById("detail-title").textContent = enquiry.name;
    document.getElementById("detail-email").textContent = enquiry.email;
    document.getElementById("detail-service").textContent = enquiry.service;
    document.getElementById("detail-date").textContent = formatDate(enquiry.created_at);
    document.getElementById("detail-status").innerHTML = statusBadge(enquiry.status);
    document.getElementById("detail-message").textContent = enquiry.message;
    document.getElementById("status-select").value = enquiry.status;
    if (!dialog.open) dialog.showModal();
  } catch (error) {
    showToast(error.message, true);
  }
}

document.getElementById("status-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const saveBtn = document.getElementById("status-save");
  const status = document.getElementById("status-select").value;
  saveBtn.disabled = true;
  saveBtn.textContent = "Saving…";
  try {
    const { data, message } = await api.changeStatus(state.selectedId, status);
    renderSummary(data.summary); // fresh counts in the same response
    dialog.close();
    showToast(message || `Status changed to ${status}.`);
    await load();
  } catch (error) {
    showToast(error.message, true);
  } finally {
    saveBtn.disabled = false;
    saveBtn.textContent = "Save status";
  }
});

document.getElementById("detail-close").addEventListener("click", () => dialog.close());
dialog.addEventListener("click", (event) => {
  if (event.target === dialog) dialog.close();
});
dialog.addEventListener("close", () => state.lastTrigger?.focus?.());

/* ---------- events: one filter box, no duplicates ---------- */

document.querySelectorAll(".filter-btn").forEach((btn) => {
  btn.addEventListener("click", () => {
    if (state.status !== btn.dataset.filter) {
      state.status = btn.dataset.filter;
      load();
    }
  });
});

searchInput.addEventListener("input", debounce(() => {
  state.search = searchInput.value.trim();
  load();
}, 300));

serviceSelect.addEventListener("change", () => {
  state.service = serviceSelect.value;
  load();
});

clearBtn.addEventListener("click", () => {
  state.search = "";
  state.service = "";
  state.status = "All";
  searchInput.value = "";
  serviceSelect.value = "";
  load();
});

listEl.addEventListener("click", (event) => {
  const item = event.target.closest(".enquiry-item");
  if (item) openDetail(Number(item.dataset.id), item);
});

load();
