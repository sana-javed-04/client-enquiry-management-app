/**
 * API client: every call to the backend goes through this file.
 * If an endpoint changes later, it only needs editing here.
 */

async function request(url, options = {}) {
  let response;
  try {
    response = await fetch(url, {
      headers: { "Content-Type": "application/json" },
      ...options,
    });
  } catch {
    throw { message: "Could not reach the server. Please check that the app is running." };
  }

  const body = await response.json().catch(() => ({}));
  if (!response.ok || body.success === false) {
    throw {
      message: body.message || "Something went wrong. Please try again.",
      errors: body.errors || {},
    };
  }
  return body;
}

export const enquiryApi = {
  list({ search = "", service = "", status = "" } = {}) {
    const params = new URLSearchParams({ search, service, status });
    return request(`/api/enquiries?${params}`);
  },
  create(payload) {
    return request("/api/enquiries", { method: "POST", body: JSON.stringify(payload) });
  },
  get(id) {
    return request(`/api/enquiries/${id}`);
  },
  changeStatus(id, status) {
    return request(`/api/enquiries/${id}/status`, {
      method: "PATCH",
      body: JSON.stringify({ status }),
    });
  },
};
