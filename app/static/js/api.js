/** All backend calls in one place.
 *
 * Every endpoint returns { success, data, message, errors? }.
 * On failure this throws an Error with `.errors` (field messages) attached,
 * so pages can show exactly what went wrong.
 */
async function request(url, options = {}) {
  const csrf = document.querySelector('meta[name="csrf-token"]')?.content;
  let response;
  try {
    response = await fetch(url, {
      headers: {
        "Content-Type": "application/json",
        ...(csrf ? { "X-CSRF-Token": csrf } : {}),
      },
      ...options,
    });
  } catch {
    throw new Error("Could not reach the server. Check your connection and try again.");
  }
  const body = await response.json().catch(() => ({}));
  if (response.status === 401) {
    // Session ended: team pages go back to the login screen.
    location.href = `/team/login?next=${encodeURIComponent(location.pathname)}`;
    throw new Error("Please log in as a team member.");
  }
  if (!response.ok || body.success === false) {
    const error = new Error(body.message || "Something went wrong. Please try again.");
    error.errors = body.errors || {};
    error.status = response.status;
    throw error;
  }
  return body; // { success, data, message }
}

export const api = {
  /** List + summary counts. filters: { search, status, service }. Team login required. */
  listEnquiries({ search = "", status = "All", service = "" } = {}) {
    const params = new URLSearchParams();
    if (search) params.set("search", search);
    if (status && status !== "All") params.set("status", status);
    if (service) params.set("service", service);
    const query = params.toString();
    return request(`/api/enquiries${query ? `?${query}` : ""}`);
  },
  createEnquiry(payload) {
    return request("/api/enquiries", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },
  getEnquiry(id) {
    return request(`/api/enquiries/${id}`);
  },
  changeStatus(id, status) {
    return request(`/api/enquiries/${id}/status`, {
      method: "PATCH",
      body: JSON.stringify({ status }),
    });
  },
};
