/** Public page: validate, submit, and show success / error clearly. */
import { api } from "./api.js";
import { showToast } from "./ui.js";

const form = document.getElementById("enquiry-form");
const submitBtn = document.getElementById("submit-btn");
const formMessage = document.getElementById("form-message");
const messageInput = document.getElementById("message");
const messageCount = document.getElementById("message-count");

messageInput.addEventListener("input", () => {
  messageCount.textContent = `${messageInput.value.length} / ${messageInput.maxLength}`;
});

function showFieldErrors(errors = {}) {
  form.querySelectorAll("[data-error-for]").forEach((el) => {
    const message = errors[el.dataset.errorFor];
    el.textContent = message || "";
    el.hidden = !message;
  });
  form.querySelectorAll("input, select, textarea").forEach((input) => {
    input.setAttribute("aria-invalid", errors[input.name] ? "true" : "false");
  });
}

function showFormMessage(text, isSuccess) {
  formMessage.textContent = text;
  formMessage.className = `form-message ${isSuccess ? "is-success" : "is-error"}`;
  formMessage.hidden = !text;
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  showFieldErrors({});
  showFormMessage("", true);

  // Friendly client-side check first; the backend validates again.
  if (!form.checkValidity()) {
    form.reportValidity();
    return;
  }

  const payload = Object.fromEntries(new FormData(form).entries());
  submitBtn.disabled = true;
  submitBtn.textContent = "Sending…";
  try {
    const { message } = await api.createEnquiry(payload);
    form.reset();
    messageCount.textContent = `0 / ${messageInput.maxLength}`;
    showFormMessage(message || "Thank you! Your enquiry has been saved.", true);
    showToast("Enquiry sent successfully.");
  } catch (error) {
    showFieldErrors(error.errors);
    showFormMessage(error.message, false);
  } finally {
    submitBtn.disabled = false;
    submitBtn.textContent = "Send enquiry";
  }
});
