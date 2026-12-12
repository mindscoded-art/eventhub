import { useEffect, useRef, useState } from "react";
import { X, Ticket, Minus, Plus } from "lucide-react";
import { formatCurrency, formatEventDate } from "./EventCard";

export function BookTicketsModal({
  event,
  onClose,
  onConfirm,
  submitting,
  apiError,
}) {
  const [tickets, setTickets] = useState(1);
  const [localError, setLocalError] = useState("");
  const quantityInputRef = useRef(null);

  useEffect(() => {
    if (!event) return;
    setTickets(1);
    setLocalError("");
    quantityInputRef.current?.focus();
  }, [event?.id]);

  useEffect(() => {
    if (!event) return;
    const handleKeyDown = (e) => {
      if (e.key === "Escape" && !submitting) {
        onClose();
      }
    };
    window.addEventListener("keydown", handleKeyDown);
    return () => window.removeEventListener("keydown", handleKeyDown);
  }, [event, submitting, onClose]);

  if (!event) return null;

  const maxSeats = event.seats_available;
  const safeTickets = Number.isFinite(tickets) ? Math.max(0, tickets) : 0;
  const totalPrice = event.ticket_price * safeTickets;

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (submitting) return;
    setLocalError("");
    const parsed = Number(tickets);
    if (!Number.isInteger(parsed) || parsed < 1 || parsed > maxSeats) {
      setLocalError(`Please enter a whole number between 1 and ${maxSeats}.`);
      return;
    }
    const ok = await onConfirm(event.id, parsed);
    if (ok) {
      onClose();
    }
  };

  const displayedError = localError || apiError;

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-slate-950/80 backdrop-blur-sm p-4"
      role="dialog"
      aria-modal="true"
      aria-labelledby="book-modal-title"
      onClick={(e) => {
        if (e.target === e.currentTarget && !submitting) {
          onClose();
        }
      }}
    >
      <div className="glass-panel rounded-3xl max-w-md w-full p-6 shadow-2xl space-y-5">
        <div className="flex items-start justify-between gap-4">
          <div className="min-w-0">
            <span className="text-xs font-mono text-indigo-300 bg-indigo-500/15 px-2 py-0.5 rounded-md">
              {event.event_code}
            </span>
            <h2 id="book-modal-title" className="text-xl font-bold text-white mt-2">
              {event.name}
            </h2>
            <p className="text-xs text-slate-400 mt-1">
              {event.venue} • {formatEventDate(event.date_time)}
            </p>
          </div>
          <button
            type="button"
            disabled={submitting}
            onClick={onClose}
            aria-label="Close modal"
            className="p-1.5 rounded-lg text-slate-400 hover:text-white hover:bg-slate-800 cursor-pointer disabled:opacity-50"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        <form onSubmit={handleSubmit} className="space-y-4">
          <div className="rounded-2xl bg-slate-900/80 border border-slate-800 p-4 flex items-center justify-between gap-3">
            <div>
              <p className="text-xs text-slate-400">Number of Tickets</p>
              <p className="text-[11px] text-emerald-400 mt-0.5">
                {maxSeats} seats available
              </p>
            </div>
            <div className="flex items-center gap-2">
              <button
                type="button"
                disabled={submitting || tickets <= 1}
                onClick={() => setTickets((prev) => Math.max(1, Number(prev) - 1))}
                aria-label="Decrease tickets"
                className="w-9 h-9 rounded-xl bg-slate-800 hover:bg-slate-700 flex items-center justify-center text-white cursor-pointer disabled:opacity-50"
              >
                <Minus className="w-4 h-4" />
              </button>
              <input
                ref={quantityInputRef}
                type="number"
                min={1}
                max={maxSeats}
                step={1}
                disabled={submitting}
                value={tickets}
                onChange={(e) => setTickets(Number(e.target.value))}
                aria-label="Ticket quantity"
                className="w-16 text-center py-1.5 rounded-xl bg-slate-950 border border-slate-700 text-white font-bold focus:outline-none focus:ring-2 focus:ring-indigo-500"
              />
              <button
                type="button"
                disabled={submitting || tickets >= maxSeats}
                onClick={() => setTickets((prev) => Math.min(maxSeats, Number(prev) + 1))}
                aria-label="Increase tickets"
                className="w-9 h-9 rounded-xl bg-slate-800 hover:bg-slate-700 flex items-center justify-center text-white cursor-pointer disabled:opacity-50"
              >
                <Plus className="w-4 h-4" />
              </button>
            </div>
          </div>

          <div className="rounded-2xl bg-indigo-500/10 border border-indigo-400/20 p-4 flex items-center justify-between">
            <span className="text-sm text-slate-300">Total Amount</span>
            <span data-testid="booking-total-price" className="text-2xl font-extrabold text-white">
              {formatCurrency(totalPrice)}
            </span>
          </div>

          {displayedError && (
            <p
              role="alert"
              className="text-sm text-rose-300 bg-rose-500/15 border border-rose-500/30 rounded-xl px-3 py-2"
            >
              {displayedError}
            </p>
          )}

          <div className="flex gap-3 pt-1">
            <button
              type="button"
              disabled={submitting}
              onClick={onClose}
              className="flex-1 py-2.5 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-200 text-sm font-semibold cursor-pointer disabled:opacity-60"
            >
              Cancel
            </button>
            <button
              type="submit"
              disabled={submitting}
              className="flex-1 py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white text-sm font-semibold inline-flex items-center justify-center gap-2 cursor-pointer disabled:opacity-60 disabled:cursor-not-allowed"
            >
              <Ticket className="w-4 h-4" />
              {submitting ? "Booking..." : "Confirm Booking"}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
