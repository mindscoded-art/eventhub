import { Calendar, MapPin, Users, Ticket } from "lucide-react";

const CATEGORY_STYLES = {
  concert: "from-violet-500/20 to-fuchsia-500/10 border-violet-400/30 text-violet-300",
  conference: "from-sky-500/20 to-indigo-500/10 border-sky-400/30 text-sky-300",
  sports: "from-emerald-500/20 to-teal-500/10 border-emerald-400/30 text-emerald-300",
  theatre: "from-amber-500/20 to-orange-500/10 border-amber-400/30 text-amber-300",
};

export function formatEventDate(isoString) {
  return new Date(isoString).toLocaleString(undefined, {
    weekday: "short",
    month: "short",
    day: "numeric",
    year: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });
}

export function formatCurrency(amount) {
  return new Intl.NumberFormat("en-IN", {
    style: "currency",
    currency: "INR",
    maximumFractionDigits: 2,
  }).format(amount);
}

export function EventCard({ event, onBookClick }) {
  const hasStarted = new Date(event.date_time) <= new Date();
  const isSoldOut = event.seats_available <= 0;
  const isDisabled = hasStarted || isSoldOut;

  const badgeStyle =
    CATEGORY_STYLES[event.category?.toLowerCase()] ||
    "from-slate-500/20 to-slate-700/10 border-slate-500/30 text-slate-300";

  let buttonLabel = "Book Tickets";
  if (hasStarted) buttonLabel = "Event Started";
  else if (isSoldOut) buttonLabel = "Sold Out";

  return (
    <article className="glass-panel rounded-2xl p-5 flex flex-col justify-between hover:border-indigo-400/40 transition duration-200 group">
      <div>
        <div className="flex items-center justify-between gap-2 mb-4">
          <span
            className={`px-2.5 py-1 rounded-full text-xs font-semibold uppercase tracking-wider bg-gradient-to-r border ${badgeStyle}`}
          >
            {event.category}
          </span>
          <span className="text-xs font-mono text-slate-400 bg-slate-900/90 px-2.5 py-1 rounded-lg border border-slate-800">
            {event.event_code}
          </span>
        </div>

        <h3 className="text-lg font-bold text-white mb-2 group-hover:text-indigo-300 transition">
          {event.name}
        </h3>

        <div className="space-y-2 text-sm text-slate-300 mb-5">
          <div className="flex items-center gap-2 text-slate-400">
            <MapPin className="w-4 h-4 text-indigo-400 shrink-0" />
            <span className="truncate">{event.venue}</span>
          </div>
          <div className="flex items-center gap-2 text-slate-400">
            <Calendar className="w-4 h-4 text-indigo-400 shrink-0" />
            <span>{formatEventDate(event.date_time)}</span>
          </div>
          <div className="flex items-center gap-2">
            <Users className="w-4 h-4 text-emerald-400 shrink-0" />
            {isSoldOut ? (
              <span className="text-rose-400 font-semibold">0 seats left</span>
            ) : event.seats_available <= 10 ? (
              <span className="text-amber-300 font-semibold">
                Only {event.seats_available} seats left!
              </span>
            ) : (
              <span className="text-emerald-300 font-medium">
                {event.seats_available} seats available
              </span>
            )}
          </div>
        </div>
      </div>

      <div className="pt-4 border-t border-slate-800/80 flex items-center justify-between gap-3">
        <div>
          <p className="text-[11px] uppercase tracking-wider text-slate-400 font-medium">
            Per Ticket
          </p>
          <p className="text-xl font-extrabold text-white">
            {formatCurrency(event.ticket_price)}
          </p>
        </div>

        <button
          type="button"
          disabled={isDisabled}
          onClick={() => onBookClick(event)}
          className={`inline-flex items-center gap-2 px-4 py-2.5 rounded-xl text-sm font-semibold transition ${
            isDisabled
              ? "bg-slate-800 text-slate-500 cursor-not-allowed border border-slate-700/60"
              : "bg-indigo-600 hover:bg-indigo-500 text-white shadow-lg shadow-indigo-500/20 cursor-pointer"
          }`}
        >
          <Ticket className="w-4 h-4" />
          {buttonLabel}
        </button>
      </div>
    </article>
  );
}
