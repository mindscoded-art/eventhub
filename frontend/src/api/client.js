const rawBaseUrl = import.meta.env?.VITE_API_BASE_URL || "/api";
export const API_BASE = rawBaseUrl.replace(/\/+$/, "") || "/api";

export class ApiError extends Error {
  constructor(message, status) {
    super(message);
    this.name = "ApiError";
    this.status = status;
  }
}

async function request(path, { method = "GET", body, token } = {}) {
  const headers = {};
  if (body !== undefined) {
    headers["Content-Type"] = "application/json";
  }
  if (token) {
    headers["Authorization"] = `Bearer ${token}`;
  }

  const response = await fetch(`${API_BASE}${path}`, {
    method,
    headers,
    body: body !== undefined ? JSON.stringify(body) : undefined,
  });

  if (response.status === 204) {
    return null;
  }

  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    const detail = Array.isArray(data.detail)
      ? data.detail.map((item) => item.msg || JSON.stringify(item)).join(", ")
      : data.detail || "Something went wrong";
    throw new ApiError(detail, response.status);
  }
  return data;
}

export const api = {
  register: (payload) =>
    request("/auth/register", { method: "POST", body: payload }),

  login: (payload) =>
    request("/auth/login", { method: "POST", body: payload }),

  getMe: (token) =>
    request("/auth/me", { token }),

  listEvents: (token, includePast = false) =>
    request(`/events${includePast ? "?include_past=true" : ""}`, { token }),

  searchEvents: (token, params = {}) => {
    const query = new URLSearchParams();
    Object.entries(params).forEach(([key, value]) => {
      if (value !== "" && value !== null && value !== undefined) {
        query.set(key, String(value));
      }
    });
    const qs = query.toString();
    return request(`/events/search${qs ? `?${qs}` : ""}`, { token });
  },

  createEvent: (token, payload) =>
    request("/events", { method: "POST", body: payload, token }),

  updateEvent: (token, eventId, payload) =>
    request(`/events/${eventId}`, { method: "PUT", body: payload, token }),

  deleteEvent: (token, eventId) =>
    request(`/events/${eventId}`, { method: "DELETE", token }),

  addSeats: (token, eventId, seats) =>
    request(`/events/${eventId}/add-seats`, {
      method: "POST",
      body: { seats },
      token,
    }),

  bookTickets: (token, eventId, tickets) =>
    request(`/events/${eventId}/book`, {
      method: "POST",
      body: { tickets },
      token,
    }),

  getMyBookings: (token) =>
    request("/bookings/me", { token }),

  cancelBooking: (token, bookingId) =>
    request(`/bookings/${bookingId}/cancel`, { method: "POST", token }),
};
