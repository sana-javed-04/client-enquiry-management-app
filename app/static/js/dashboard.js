/**
 * Team dashboard behaviour: list, search/filter, view details and
 * change status. Rendering helpers live in ui.js and network calls
 * live in api.js, so this file only coordinates user actions.
 */

import { enquiryApi } from "./api.js";
import { createEnquiryItem, formatDate, showToast, statusClass } from "./ui.js";

const state = { selectedId: null };
const $ = (selector) => document.querySelector(selector);

function currentFilters() {
  return {
    search: $("#search").value.trim(),
    service: $("#filter-service").value,
    status: $("#filter-status").value,
  };
}

function renderStats(stats) {
  $("#stat-total").textContent = stats.total;
  $("#stat-new").textContent = stats["New"];
  $("#stat-review").textContent = stats["In Review"];
  $("#stat-closed").textContent = stats["Closed"];
}

async function loadEnquiries() {
  try {
    const { data } = await enquiryApi.list(currentFilters());
    const list = $("#enquiry-list");
    list.replaceChildren(
      ...data.enquiries.map((enquiry) => createEnquiryItem(enquiry, openDetails))
    );
    $("#empty-state").hidden = data.enquiries.length > 0;
    $("#result-count").textContent = `${data.enquiries.length} shown`;
    renderStats(data.stats);
  } catch (error) {
    showToast(error.message, true);
  }
}

async function openDetails(id) {
  try {
    const { data: enquiry } = await enquiryApi.get(id);
    state.selectedId = enquiry.id;
    $("#detail-name").textContent = enquiry.name;
    $("#detail-email").textContent = enquiry.email;
    $("#detail-service").textContent = enquiry.service;
    $("#detail-date").textContent = formatDate(enquiry.created_at);
    $("#detail-message").textContent = enquiry.message;
    const badge = $("#detail-status");
    badge.textContent = enquiry.status;
    badge.className = statusClass(enquiry.status);
    $("#status-select").value = enquiry.status;
    $("#detail-modal").hidden = false;
    $("#modal-close").focus();
  } catch (error) {
    showToast(error.message, true);
  }
}

function closeDetails() {
  $("#detail-modal").hidden = true;
  state.selectedId = null;
}

async function handleStatusChange(event) {
  event.preventDefault();
  if (!state.selectedId) return;
  try {
    const result = await enquiryApi.changeStatus(state.selectedId, $("#status-select").value);
    showToast(result.message);
    closeDetails();
    await loadEnquiries();
  } catch (error) {
    showToast(error.message, true);
  }
}

// Small delay while typing, so search does not call the API on every key.
let searchTimer;
$("#search").addEventListener("input", () => {
  clearTimeout(searchTimer);
  searchTimer = setTimeout(loadEnquiries, 300);
});
$("#filter-service").addEventListener("change", loadEnquiries);
$("#filter-status").addEventListener("change", loadEnquiries);
$("#status-form").addEventListener("submit", handleStatusChange);
$("#modal-close").addEventListener("click", closeDetails);
$("#detail-modal").addEventListener("click", (event) => {
  if (event.target.id === "detail-modal") closeDetails();
});
document.addEventListener("keydown", (event) => {
  if (event.key === "Escape") closeDetails();
});

loadEnquiries();
