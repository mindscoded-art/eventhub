import { render, screen, fireEvent } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { EventCard } from "./components/EventCard";
import { MyBookingsView } from "./components/MyBookingsView";
import { AuthView } from "./components/AuthView";

describe("EventHub Frontend Components", () => {
  it("disables Book button when event is sold out", () => {
    const soldOutEvent = {
      id: 1,
      event_code: "CON-01",
      name: "Sold Out Concert",
      venue: "Arena",
      category: "concert",
      date_time: new Date(Date.now() + 86400000).toISOString(),
      ticket_price: 1200,
      seats_available: 0,
    };

    render(<EventCard event={soldOutEvent} onBookClick={vi.fn()} />);
    const button = screen.getByRole("button", { name: /sold out/i });
    expect(button).toBeDisabled();
  });

  it("disables Book button when event has already started", () => {
    const startedEvent = {
      id: 2,
      event_code: "CONF-02",
      name: "Started Conference",
      venue: "Hall B",
      category: "conference",
      date_time: new Date(Date.now() - 3600000).toISOString(),
      ticket_price: 900,
      seats_available: 25,
    };

    render(<EventCard event={startedEvent} onBookClick={vi.fn()} />);
    const button = screen.getByRole("button", { name: /event started/i });
    expect(button).toBeDisabled();
  });

  it("enables Book button for upcoming event with available seats and opens callback", () => {
    const onBook = vi.fn();
    const upcomingEvent = {
      id: 3,
      event_code: "SPT-03",
      name: "Championship Final",
      venue: "National Stadium",
      category: "sports",
      date_time: new Date(Date.now() + 86400000).toISOString(),
      ticket_price: 1500,
      seats_available: 12,
    };

    render(<EventCard event={upcomingEvent} onBookClick={onBook} />);
    const button = screen.getByRole("button", { name: /book tickets/i });
    expect(button).toBeEnabled();
    fireEvent.click(button);
    expect(onBook).toHaveBeenCalledWith(upcomingEvent);
  });

  it("renders MyBookingsView with Cancel button only on active upcoming bookings", () => {
    const onCancel = vi.fn();
    const bookings = [
      {
        id: 10,
        tickets: 2,
        total_price: 2000,
        booked_at: new Date().toISOString(),
        status: "confirmed",
        event: {
          id: 1,
          event_code: "CON-10",
          name: "Active Concert",
          venue: "City Hall",
          category: "concert",
          date_time: new Date(Date.now() + 86400000).toISOString(),
          ticket_price: 1000,
        },
      },
      {
        id: 11,
        tickets: 1,
        total_price: 800,
        booked_at: new Date().toISOString(),
        status: "cancelled",
        event: {
          id: 2,
          event_code: "THT-11",
          name: "Cancelled Theatre",
          venue: "Opera House",
          category: "theatre",
          date_time: new Date(Date.now() + 86400000).toISOString(),
          ticket_price: 800,
        },
      },
    ];

    render(
      <MyBookingsView
        bookings={bookings}
        loading={false}
        onCancelBooking={onCancel}
        cancellingId={null}
      />
    );

    const cancelButtons = screen.getAllByRole("button", { name: /cancel/i });
    expect(cancelButtons).toHaveLength(1);
    fireEvent.click(cancelButtons[0]);
    expect(onCancel).toHaveBeenCalledWith(10);
  });

  it("toggles between Sign In and Register forms in AuthView", () => {
    render(
      <AuthView
        onLogin={vi.fn()}
        onRegister={vi.fn()}
        loading={false}
        error=""
      />
    );

    expect(screen.queryByPlaceholderText("Suyash Dwivedi")).not.toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: "Register" }));
    expect(screen.getByPlaceholderText("Suyash Dwivedi")).toBeInTheDocument();
  });
});
