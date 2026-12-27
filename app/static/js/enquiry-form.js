/**
 * Public enquiry page behaviour: validate the form and send it to the
 * backend. Clients only ever see this page; reviewing enquiries happens
 * on the team dashboard (dashboard.js).
 */

import { enquiryApi } from "./api.js";
import { showFieldErrors, showFormMessage, showToast } from "./ui.js";

const $ = (selector) => document.querySelector(selector);

function validateForm(payload) {
  const errors = {};
  if (payload.name.length < 2) errors.name = "Please enter your full name.";
  if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(payload.email)) {
    errors.email = "Please enter a valid email address, like name@example.com.";
  }
  if (!payload.service) errors.service = "Please select a service.";
  if (payload.message.length < 10) {
    errors.message = "Please write a short message (at least 10 characters).";
  }
  return errors;
}

async function handleSubmit(event) {
  event.preventDefault();
  const payload = {
    name: $("#name").value.trim(),
    email: $("#email").value.trim(),
    service: $("#service").value,
    message: $("#message").value.trim(),
  };

  const errors = validateForm(payload);
  showFieldErrors(errors);
  showFormMessage("", "");
  if (Object.keys(errors).length > 0) return;

  const button = $("#submit-btn");
  button.disabled = true;
  button.textContent = "Sending...";
  try {
    const result = await enquiryApi.create(payload);
    event.target.reset();
    showFieldErrors({});
    showFormMessage(
      `${result.message} Our team will review it and contact you soon.`,
      "success"
    );
    showToast(result.message);
  } catch (error) {
    showFieldErrors(error.errors);
    showFormMessage(error.message, "error");
  } finally {
    button.disabled = false;
    button.textContent = "Submit Enquiry";
  }
}

$("#enquiry-form").addEventListener("submit", handleSubmit);
