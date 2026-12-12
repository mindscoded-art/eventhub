import { useState } from "react";
import { X, Ticket, Minus, Plus } from "lucide-react";
import { formatCurrency, formatEventDate } from "./EventCard";

export function BookTicketsModal({ event, onClose, onConfirm, submitting }) {
  const [tickets, setTickets] = useState(1);
  const [localError, setLocalError] = useState("");

  if (!event) return null;

  const maxSeats = event.seats_available;
  const totalPrice = event.ticket_price * tickets;

  const handleSubmit = async (e) => {
    e.preventDefault();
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

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-slate-950/80 backdrop-blur-sm p-4"
      role="dialog"
      aria-modal="true"
      aria-labelledby="book-modal-title"
    >
      <div className="glass-panel rounded-3xl max-w-md w-full p-6 shadow-2xl space-y-5">
        <div className="flex items-start justify-between gap-4">
          <div>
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
            onClick={onClose}
            aria-label="Close modal"
            className="p-1.5 rounded-lg text-slate-400 hover:text-white hover:bg-slate-800 cursor-pointer"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        <form onSubmit={handleSubmit} className="space-y-4">
          <div className="rounded-2xl bg-slate-900/80 border border-slate-800 p-4 flex items-center justify-between">
            <div>
              <p className="text-xs text-slate-400">Number of Tickets</p>
              <p className="text-[11px] text-emerald-400 mt-0.5">
                {maxSeats} seats available
              </p>
            </div>
            <div className="flex items-center gap-2">
              <button
                type="button"
                onClick={() => setTickets((prev) => Math.max(1, prev - 1))}
                aria-label="Decrease tickets"
                className="w-9 h-9 rounded-xl bg-slate-800 hover:bg-slate-700 flex items-center justify-center text-white cursor-pointer"
              >
                <Minus className="w-4 h-4" />
              </button>
              <input
                type="number"
                min={1}
                max={maxSeats}
                step={1}
                value={tickets}
                onChange={(e) => setTickets(Number(e.target.value))}
                aria-label="Ticket quantity"
                className="w-16 text-center py-1.5 rounded-xl bg-slate-950 border border-slate-700 text-white font-bold"
              />
              <button
                type="button"
                onClick={() => setTickets((prev) => Math.min(maxSeats, prev + 1))}
                aria-label="Increase tickets"
                className="w-9 h-9 rounded-xl bg-slate-800 hover:bg-slate-700 flex items-center justify-center text-white cursor-pointer"
              >
                <Plus className="w-4 h-4" />
              </button>
            </div>
          </div>

          <div className="rounded-2xl bg-indigo-500/10 border border-indigo-400/20 p-4 flex items-center justify-between">
            <span className="text-sm text-slate-300">Total Amount</span>
            <span className="text-2xl font-extrabold text-white">
              {formatCurrency(totalPrice)}
            </span>
          </div>

          {localError && (
            <p className="text-sm text-rose-300 bg-rose-500/15 border border-rose-500/30 rounded-xl px-3 py-2">
              {localError}
            </p>
          )}

          <div className="flex gap-3 pt-1">
            <button
              type="button"
              onClick={onClose}
              className="flex-1 py-2.5 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-200 text-sm font-semibold cursor-pointer"
            >
              Cancel
            </button>
            <button
              type="submit"
              disabled={submitting}
              className="flex-1 py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white text-sm font-semibold inline-flex items-center justify-center gap-2 cursor-pointer disabled:opacity-60"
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
