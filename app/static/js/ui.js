/**
 * Reusable UI helpers: rendering enquiries, badges, toasts and errors.
 * Text from users is always inserted with textContent (never innerHTML),
 * so enquiry text can never inject HTML into the page.
 */

export function statusClass(status) {
  return `badge badge-${status.toLowerCase().replaceAll(" ", "-")}`;
}

export function formatDate(value) {
  const date = new Date(value.replace(" ", "T"));
  if (Number.isNaN(date.getTime())) return value;
  return date.toLocaleDateString(undefined, {
    day: "numeric", month: "short", year: "numeric",
  });
}

export function createEnquiryItem(enquiry, onOpen) {
  const item = document.createElement("button");
  item.type = "button";
  item.className = "enquiry-item";
  item.addEventListener("click", () => onOpen(enquiry.id));

  const name = document.createElement("span");
  name.className = "enquiry-name";
  name.textContent = enquiry.name;

  const badge = document.createElement("span");
  badge.className = statusClass(enquiry.status);
  badge.textContent = enquiry.status;

  const meta = document.createElement("span");
  meta.className = "enquiry-meta";
  meta.textContent = `${enquiry.service} · Submitted ${formatDate(enquiry.created_at)}`;

  item.append(name, badge, meta);
  return item;
}

let toastTimer;
export function showToast(message, isError = false) {
  const toast = document.querySelector("#toast");
  toast.textContent = message;
  toast.className = `toast${isError ? " error" : ""}`;
  toast.hidden = false;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => { toast.hidden = true; }, 4000);
}

export function showFieldErrors(errors = {}) {
  document.querySelectorAll("[data-error-for]").forEach((slot) => {
    slot.textContent = errors[slot.dataset.errorFor] || "";
  });
  ["name", "email", "service", "message"].forEach((field) => {
    document.querySelector(`#${field}`).classList.toggle("invalid", Boolean(errors[field]));
  });
}

export function showFormMessage(message, type) {
  const box = document.querySelector("#form-message");
  box.textContent = message;
  box.className = `form-message ${type}`;
  box.hidden = !message;
}
