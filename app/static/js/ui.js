/** Reusable UI pieces: toast messages and status badges. */
import { escapeHtml } from "./utils.js";

let toastTimer;
export function showToast(message, isError = false) {
  const toast = document.getElementById("toast");
  if (!toast) return;
  toast.textContent = message;
  toast.classList.toggle("is-error", isError);
  toast.hidden = false;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => { toast.hidden = true; }, 3500);
}

export const statusBadge = (status) =>
  `<span class="badge" data-status="${escapeHtml(status)}">${escapeHtml(status)}</span>`;
