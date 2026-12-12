import { render, screen, fireEvent, waitFor, within } from "@testing-library/react";
import { beforeEach, afterEach, describe, expect, it, vi } from "vitest";
import App from "./App";
import { EventCard } from "./components/EventCard";
import { BookTicketsModal } from "./components/BookTicketsModal";
import { MyBookingsView } from "./components/MyBookingsView";
import { AuthView } from "./components/AuthView";

function jsonResponse(body, status = 200) {
  return Promise.resolve({
    ok: status >= 200 && status < 300,
    status,
    json: () => Promise.resolve(body),
  });
}

const FUTURE_DATE = new Date(Date.now() + 7 * 86400000).toISOString();
const PAST_DATE = new Date(Date.now() - 3600000).toISOString();

const SAMPLE_EVENTS = [
  {
    id: 1,
    event_code: "CON-2027-01",
    name: "Arijit Singh Symphony Tour",
    venue: "JLN Stadium, New Delhi",
    category: "concert",
    date_time: FUTURE_DATE,
    ticket_price: 1500,
    seats_available: 12,
  },
  {
    id: 2,
    event_code: "CONF-2027-02",
    name: "FastAPI Summit",
    venue: "BIEC, Bengaluru",
    category: "conference",
    date_time: FUTURE_DATE,
    ticket_price: 2000,
    seats_available: 0,
  },
];

describe("EventHub Frontend Components & Workflows", () => {
  beforeEach(() => {
    localStorage.clear();
  });

  afterEach(() => {
    vi.restoreAllMocks();
  });

  it("handles login form submission and displays upcoming events dashboard", async () => {
    const fetchMock = vi.spyOn(globalThis, "fetch").mockImplementation((url) => {
      if (url.endsWith("/auth/login")) {
        return jsonResponse({
          access_token: "jwt-token-123",
          token_type: "bearer",
          user: { id: 1, full_name: "Suyash Dwivedi", email: "suyash@eventhub.com", role: "user" },
        });
      }
      if (url.endsWith("/auth/me")) {
        return jsonResponse({
          id: 1,
          full_name: "Suyash Dwivedi",
          email: "suyash@eventhub.com",
          role: "user",
        });
      }
      if (url.endsWith("/events")) {
        return jsonResponse(SAMPLE_EVENTS);
      }
      if (url.endsWith("/bookings/me")) {
        return jsonResponse([]);
      }
      return jsonResponse({}, 404);
    });

    render(<App />);

    fireEvent.change(screen.getByLabelText("Email Address"), {
      target: { value: "suyash@eventhub.com" },
    });
    fireEvent.change(screen.getByLabelText("Password"), {
      target: { value: "User@123" },
    });
    fireEvent.click(screen.getByRole("button", { name: /sign in to eventhub/i }));

    expect(await screen.findByText("Arijit Singh Symphony Tour")).toBeInTheDocument();
    expect(screen.getByText("FastAPI Summit")).toBeInTheDocument();
    expect(fetchMock).toHaveBeenCalledWith(
      "/api/auth/login",
      expect.objectContaining({ method: "POST" })
    );
  });

  it("displays meaningful error on invalid login", async () => {
    vi.spyOn(globalThis, "fetch").mockImplementation(() =>
      jsonResponse({ detail: "Invalid email or password" }, 401)
    );

    render(<App />);
    fireEvent.change(screen.getByLabelText("Email Address"), {
      target: { value: "wrong@example.com" },
    });
    fireEvent.change(screen.getByLabelText("Password"), {
      target: { value: "WrongPass" },
    });
    fireEvent.click(screen.getByRole("button", { name: /sign in to eventhub/i }));

    expect(await screen.findByRole("alert")).toHaveTextContent("Invalid email or password");
  });

  it("handles registration form submission and auto-login", async () => {
    const fetchMock = vi.spyOn(globalThis, "fetch").mockImplementation((url) => {
      if (url.endsWith("/auth/register")) {
        return jsonResponse(
          { id: 2, full_name: "New User", email: "new@example.com", role: "user" },
          201
        );
      }
      if (url.endsWith("/auth/login")) {
        return jsonResponse({
          access_token: "jwt-new",
          token_type: "bearer",
          user: { id: 2, full_name: "New User", email: "new@example.com", role: "user" },
        });
      }
      if (url.endsWith("/auth/me")) {
        return jsonResponse({ id: 2, full_name: "New User", email: "new@example.com", role: "user" });
      }
      if (url.endsWith("/events")) return jsonResponse(SAMPLE_EVENTS);
      if (url.endsWith("/bookings/me")) return jsonResponse([]);
      return jsonResponse({}, 404);
    });

    render(<App />);
    fireEvent.click(screen.getByRole("button", { name: "Register" }));
    fireEvent.change(screen.getByLabelText("Full Name"), {
      target: { value: "New User" },
    });
    fireEvent.change(screen.getByLabelText("Email Address"), {
      target: { value: "new@example.com" },
    });
    fireEvent.change(screen.getByLabelText("Password"), {
      target: { value: "StrongPass123!" },
    });
    fireEvent.click(screen.getByRole("button", { name: /create free account/i }));

    expect(await screen.findByText("Arijit Singh Symphony Tour")).toBeInTheDocument();
    expect(fetchMock).toHaveBeenCalledWith(
      "/api/auth/register",
      expect.objectContaining({ method: "POST" })
    );
  });

  it("submits search filters, resets filters, and preserves filters after booking", async () => {
    localStorage.setItem("eventhub_token", "valid-token");
    const fetchMock = vi.spyOn(globalThis, "fetch").mockImplementation((url) => {
      if (url.endsWith("/auth/me")) {
        return jsonResponse({ id: 1, full_name: "User", email: "u@example.com", role: "user" });
      }
      if (url.startsWith("/api/events/search")) {
        return jsonResponse([SAMPLE_EVENTS[0]]);
      }
      if (url.endsWith("/events")) {
        return jsonResponse(SAMPLE_EVENTS);
      }
      if (url.endsWith("/bookings/me")) {
        return jsonResponse([]);
      }
      if (url.endsWith("/events/1/book")) {
        return jsonResponse({ id: 50, tickets: 2, total_price: 3000, status: "confirmed" }, 201);
      }
      return jsonResponse({}, 404);
    });

    render(<App />);
    expect(await screen.findByText("FastAPI Summit")).toBeInTheDocument();

    fireEvent.change(screen.getByLabelText("Search by event name"), {
      target: { value: "Arijit" },
    });
    fireEvent.click(screen.getByRole("button", { name: /apply filters/i }));

    await waitFor(() => {
      expect(screen.queryByText("FastAPI Summit")).not.toBeInTheDocument();
    });
    expect(screen.getByText("Arijit Singh Symphony Tour")).toBeInTheDocument();

    // Book while filter is active -> filter must remain applied on refresh
    fireEvent.click(screen.getByRole("button", { name: /book tickets/i }));
    const dialog = await screen.findByRole("dialog");
    fireEvent.click(within(dialog).getByRole("button", { name: /increase tickets/i }));
    expect(within(dialog).getByTestId("booking-total-price")).toHaveTextContent("3,000");
    fireEvent.click(within(dialog).getByRole("button", { name: /confirm booking/i }));

    await waitFor(() => {
      expect(screen.queryByRole("dialog")).not.toBeInTheDocument();
    });
    expect(screen.queryByText("FastAPI Summit")).not.toBeInTheDocument();

    // Reset filters restores all events
    fireEvent.click(screen.getByRole("button", { name: /reset filters/i }));
    expect(await screen.findByText("FastAPI Summit")).toBeInTheDocument();
    expect(fetchMock).toHaveBeenCalledWith(
      expect.stringContaining("/api/events/search?name=Arijit"),
      expect.any(Object)
    );
  });

  it("handles booking failure inside modal and closes on Escape key", async () => {
    const onConfirm = vi.fn().mockResolvedValue(false);
    const onClose = vi.fn();
    render(
      <BookTicketsModal
        event={SAMPLE_EVENTS[0]}
        onClose={onClose}
        onConfirm={onConfirm}
        submitting={false}
        apiError="Only 1 seat remaining"
      />
    );

    expect(screen.getByRole("alert")).toHaveTextContent("Only 1 seat remaining");
    fireEvent.keyDown(window, { key: "Escape" });
    expect(onClose).toHaveBeenCalled();
  });

  it("prevents duplicate booking submissions while pending", () => {
    const onConfirm = vi.fn();
    render(
      <BookTicketsModal
        event={SAMPLE_EVENTS[0]}
        onClose={vi.fn()}
        onConfirm={onConfirm}
        submitting={true}
        apiError=""
      />
    );

    const submitBtn = screen.getByRole("button", { name: /booking\.\.\./i });
    expect(submitBtn).toBeDisabled();
  });

  it("disables Book button when event is sold out or already started", () => {
    render(<EventCard event={SAMPLE_EVENTS[1]} onBookClick={vi.fn()} />);
    expect(screen.getByRole("button", { name: /sold out/i })).toBeDisabled();

    render(
      <EventCard
        event={{ ...SAMPLE_EVENTS[0], date_time: PAST_DATE }}
        onBookClick={vi.fn()}
      />
    );
    expect(screen.getByRole("button", { name: /event started/i })).toBeDisabled();
  });

  it("cancels booking from My Bookings and refreshes state", async () => {
    localStorage.setItem("eventhub_token", "valid-token");
    let cancelled = false;
    vi.spyOn(globalThis, "fetch").mockImplementation((url) => {
      if (url.endsWith("/auth/me")) {
        return jsonResponse({ id: 1, full_name: "User", email: "u@example.com", role: "user" });
      }
      if (url.endsWith("/events")) return jsonResponse(SAMPLE_EVENTS);
      if (url.endsWith("/bookings/me")) {
        return jsonResponse([
          {
            id: 10,
            tickets: 2,
            total_price: 3000,
            booked_at: new Date().toISOString(),
            status: cancelled ? "cancelled" : "confirmed",
            event: SAMPLE_EVENTS[0],
          },
        ]);
      }
      if (url.endsWith("/bookings/10/cancel")) {
        cancelled = true;
        return jsonResponse({ id: 10, status: "cancelled" });
      }
      return jsonResponse({}, 404);
    });

    render(<App />);
    expect(await screen.findByText("Arijit Singh Symphony Tour")).toBeInTheDocument();

    fireEvent.click(screen.getByRole("button", { name: /my bookings/i }));
    const cancelBtn = await screen.findByRole("button", { name: /^cancel$/i });
    fireEvent.click(cancelBtn);

    expect(await screen.findByText(/booking cancelled and seats restored/i)).toBeInTheDocument();
  });

  it("allows admin to submit event creation form, add seats, and confirm deletion", async () => {
    localStorage.setItem("eventhub_token", "admin-token");
    const fetchMock = vi.spyOn(globalThis, "fetch").mockImplementation((url, options = {}) => {
      if (url.endsWith("/auth/me")) {
        return jsonResponse({ id: 9, full_name: "Admin", email: "admin@eventhub.com", role: "admin" });
      }
      if (url.endsWith("/events") && options.method === "POST") {
        return jsonResponse({ ...SAMPLE_EVENTS[0], id: 99, event_code: "NEW-99" }, 201);
      }
      if (url.endsWith("/events/1/add-seats") && options.method === "POST") {
        return jsonResponse({ ...SAMPLE_EVENTS[0], seats_available: 37 });
      }
      if (url.endsWith("/events/1") && options.method === "DELETE") {
        return Promise.resolve({ ok: true, status: 204, json: () => Promise.resolve(null) });
      }
      if (url.includes("/events")) {
        return jsonResponse(SAMPLE_EVENTS);
      }
      if (url.endsWith("/bookings/me")) return jsonResponse([]);
      return jsonResponse({}, 404);
    });

    render(<App />);
    fireEvent.click(await screen.findByRole("button", { name: /admin studio/i }));

    fireEvent.change(screen.getByLabelText("Event Code"), { target: { value: "NEW-99" } });
    fireEvent.change(screen.getByLabelText("Event Name"), { target: { value: "Jazz Gala" } });
    fireEvent.change(screen.getByLabelText("Venue"), { target: { value: "Grand Opera" } });
    fireEvent.change(screen.getByLabelText("Date & Time"), { target: { value: "2027-06-15T19:00" } });
    fireEvent.change(screen.getByLabelText("Ticket Price (₹)"), { target: { value: "1200" } });
    fireEvent.change(screen.getByLabelText("Seats Available"), { target: { value: "100" } });
    fireEvent.click(screen.getByRole("button", { name: /publish event/i }));

    await waitFor(() => {
      expect(fetchMock).toHaveBeenCalledWith(
        "/api/events",
        expect.objectContaining({ method: "POST" })
      );
    });

    // Add seats to first event
    const addSeatsInput = screen.getByLabelText("Add seats for Arijit Singh Symphony Tour");
    fireEvent.change(addSeatsInput, { target: { value: "25" } });
    fireEvent.click(screen.getAllByRole("button", { name: /add seats/i })[0]);
    await waitFor(() => {
      expect(fetchMock).toHaveBeenCalledWith(
        "/api/events/1/add-seats",
        expect.objectContaining({ method: "POST" })
      );
    });

    // Two-step delete confirmation prevents accidental deletion
    fireEvent.click(screen.getAllByRole("button", { name: /^delete$/i })[0]);
    fireEvent.click(screen.getByRole("button", { name: /confirm delete/i }));
    await waitFor(() => {
      expect(fetchMock).toHaveBeenCalledWith(
        "/api/events/1",
        expect.objectContaining({ method: "DELETE" })
      );
    });
  });

  it("submits only modified metadata fields on event edit and omits stale seats_available", async () => {
    localStorage.setItem("eventhub_token", "admin-token");
    const putBodies = [];
    vi.spyOn(globalThis, "fetch").mockImplementation((url, options = {}) => {
      if (url.endsWith("/auth/me")) {
        return jsonResponse({ id: 9, full_name: "Admin", email: "admin@eventhub.com", role: "admin" });
      }
      if (url.endsWith("/events/1") && options.method === "PUT") {
        putBodies.push(JSON.parse(options.body));
        return jsonResponse({ ...SAMPLE_EVENTS[0], name: "Updated Tour", ticket_price: 1800 });
      }
      if (url.includes("/events")) {
        return jsonResponse(SAMPLE_EVENTS);
      }
      if (url.endsWith("/bookings/me")) return jsonResponse([]);
      return jsonResponse({}, 404);
    });

    render(<App />);
    fireEvent.click(await screen.findByRole("button", { name: /admin studio/i }));

    fireEvent.click(screen.getAllByRole("button", { name: /^edit$/i })[0]);
    expect(screen.getByLabelText(/seats available/i)).toBeDisabled();

    fireEvent.change(screen.getByLabelText("Event Name"), { target: { value: "Updated Tour" } });
    fireEvent.change(screen.getByLabelText("Ticket Price (₹)"), { target: { value: "1800" } });
    fireEvent.click(screen.getByRole("button", { name: /save changes/i }));

    await waitFor(() => {
      expect(putBodies).toHaveLength(1);
    });
    expect(putBodies[0]).toEqual({
      name: "Updated Tour",
      ticket_price: 1800,
    });
    expect("seats_available" in putBodies[0]).toBe(false);
  });

  it("clears invalid auth state and redirects to login on expired 401 response", async () => {
    localStorage.setItem("eventhub_token", "expired-token");
    vi.spyOn(globalThis, "fetch").mockImplementation(() =>
      jsonResponse({ detail: "Invalid or expired authentication token" }, 401)
    );

    render(<App />);

    expect(
      await screen.findByText(/your session has expired\. please sign in again\./i)
    ).toBeInTheDocument();
    expect(localStorage.getItem("eventhub_token")).toBeNull();
  });

  it("renders MyBookingsView Cancel button only for active upcoming bookings", () => {
    const onCancel = vi.fn();
    render(
      <MyBookingsView
        bookings={[
          {
            id: 1,
            tickets: 2,
            total_price: 2000,
            booked_at: new Date().toISOString(),
            status: "confirmed",
            event: { ...SAMPLE_EVENTS[0], date_time: FUTURE_DATE },
          },
          {
            id: 2,
            tickets: 1,
            total_price: 1000,
            booked_at: new Date().toISOString(),
            status: "cancelled",
            event: { ...SAMPLE_EVENTS[0], date_time: FUTURE_DATE },
          },
        ]}
        loading={false}
        onCancelBooking={onCancel}
        cancellingId={null}
      />
    );

    const cancelButtons = screen.getAllByRole("button", { name: /cancel/i });
    expect(cancelButtons).toHaveLength(1);
  });

  it("clears error when toggling between Sign In and Register in AuthView", () => {
    const onClearError = vi.fn();
    render(
      <AuthView
        onLogin={vi.fn()}
        onRegister={vi.fn()}
        onClearError={onClearError}
        loading={false}
        error="Invalid credentials"
      />
    );

    fireEvent.click(screen.getByRole("button", { name: "Register" }));
    expect(onClearError).toHaveBeenCalled();
  });
});
