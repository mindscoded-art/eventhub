import { Calendar, MapPin, XCircle, CheckCircle2, Ban } from "lucide-react";
import { formatCurrency, formatEventDate } from "./EventCard";

export function MyBookingsView({ bookings, loading, onCancelBooking, cancellingId }) {
  const confirmedCount = bookings.filter((b) => b.status === "confirmed").length;
  const totalTickets = bookings
    .filter((b) => b.status === "confirmed")
    .reduce((sum, b) => sum + b.tickets, 0);

  return (
    <section className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl sm:text-3xl font-extrabold text-white">
            My Bookings
          </h1>
          <p className="text-sm text-slate-400 mt-1">
            Track your confirmed tickets and cancel upcoming reservations anytime before the event starts.
          </p>
        </div>

        <div className="flex gap-3">
          <div className="glass-panel rounded-2xl px-4 py-2.5 text-center">
            <p className="text-[11px] uppercase tracking-wider text-slate-400">Active</p>
            <p className="text-lg font-bold text-emerald-400">{confirmedCount}</p>
          </div>
          <div className="glass-panel rounded-2xl px-4 py-2.5 text-center">
            <p className="text-[11px] uppercase tracking-wider text-slate-400">Tickets</p>
            <p className="text-lg font-bold text-indigo-400">{totalTickets}</p>
          </div>
        </div>
      </div>

      {loading ? (
        <div className="glass-panel rounded-2xl p-10 text-center text-slate-400">
          Loading your bookings...
        </div>
      ) : bookings.length === 0 ? (
        <div className="glass-panel rounded-2xl p-10 text-center space-y-2">
          <p className="text-lg font-semibold text-white">No bookings yet</p>
          <p className="text-sm text-slate-400">
            Explore upcoming events and reserve your seats to see them here.
          </p>
        </div>
      ) : (
        <div className="grid gap-4">
          {bookings.map((booking) => {
            const eventStarted = new Date(booking.event.date_time) <= new Date();
            const isConfirmed = booking.status === "confirmed";
            const canCancel = isConfirmed && !eventStarted;

            return (
              <div
                key={booking.id}
                className="glass-panel rounded-2xl p-5 flex flex-col md:flex-row md:items-center justify-between gap-5"
              >
                <div className="space-y-2">
                  <div className="flex flex-wrap items-center gap-2.5">
                    <span
                      className={`inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-semibold uppercase ${
                        isConfirmed
                          ? "bg-emerald-500/15 text-emerald-300 border border-emerald-500/30"
                          : "bg-rose-500/15 text-rose-300 border border-rose-500/30"
                      }`}
                    >
                      {isConfirmed ? (
                        <CheckCircle2 className="w-3.5 h-3.5" />
                      ) : (
                        <Ban className="w-3.5 h-3.5" />
                      )}
                      {booking.status}
                    </span>
                    <span className="text-xs font-mono text-slate-400">
                      Booking #{booking.id} • {booking.event.event_code}
                    </span>
                  </div>

                  <h3 className="text-lg font-bold text-white">
                    {booking.event.name}
                  </h3>

                  <div className="flex flex-wrap gap-4 text-xs sm:text-sm text-slate-400">
                    <span className="inline-flex items-center gap-1.5">
                      <MapPin className="w-4 h-4 text-indigo-400" />
                      {booking.event.venue}
                    </span>
                    <span className="inline-flex items-center gap-1.5">
                      <Calendar className="w-4 h-4 text-indigo-400" />
                      {formatEventDate(booking.event.date_time)}
                    </span>
                  </div>
                  <p className="text-xs text-slate-500">
                    Booked on {formatEventDate(booking.booked_at)}
                  </p>
                </div>

                <div className="flex items-center justify-between md:justify-end gap-6 pt-4 md:pt-0 border-t md:border-t-0 border-slate-800">
                  <div className="text-left md:text-right">
                    <p className="text-xs text-slate-400">
                      {booking.tickets} {booking.tickets === 1 ? "Ticket" : "Tickets"}
                    </p>
                    <p className="text-xl font-extrabold text-white">
                      {formatCurrency(booking.total_price)}
                    </p>
                  </div>

                  {canCancel ? (
                    <button
                      type="button"
                      disabled={cancellingId === booking.id}
                      onClick={() => onCancelBooking(booking.id)}
                      className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl bg-rose-600/90 hover:bg-rose-500 text-white text-sm font-semibold transition cursor-pointer disabled:opacity-60"
                    >
                      <XCircle className="w-4 h-4" />
                      {cancellingId === booking.id ? "Cancelling..." : "Cancel"}
                    </button>
                  ) : (
                    <span className="text-xs font-medium text-slate-500 px-3 py-2 rounded-xl bg-slate-900 border border-slate-800">
                      {!isConfirmed ? "Cancelled" : "Event Started"}
                    </span>
                  )}
                </div>
              </div>
            );
          })}
        </div>
      )}
    </section>
  );
}
