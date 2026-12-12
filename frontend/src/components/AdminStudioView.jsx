import { useState } from "react";
import { PlusCircle, Pencil, Trash2, Armchair } from "lucide-react";
import { formatCurrency, formatEventDate } from "./EventCard";

const EMPTY_FORM = {
  event_code: "",
  name: "",
  venue: "",
  category: "concert",
  date_time: "",
  ticket_price: "",
  seats_available: "",
};

function toLocalInputValue(isoString) {
  const date = new Date(isoString);
  const offset = date.getTimezoneOffset();
  const local = new Date(date.getTime() - offset * 60000);
  return local.toISOString().slice(0, 16);
}

export function AdminStudioView({
  events,
  onCreateEvent,
  onUpdateEvent,
  onDeleteEvent,
  onAddSeats,
  submitting,
}) {
  const [form, setForm] = useState(EMPTY_FORM);
  const [editingId, setEditingId] = useState(null);
  const [editingEvent, setEditingEvent] = useState(null);
  const [seatInputs, setSeatInputs] = useState({});
  const [seatError, setSeatError] = useState("");
  const [confirmDeleteId, setConfirmDeleteId] = useState(null);
  const [pendingRowId, setPendingRowId] = useState(null);

  const handleEditClick = (ev) => {
    setEditingId(ev.id);
    setEditingEvent(ev);
    setConfirmDeleteId(null);
    setForm({
      event_code: ev.event_code,
      name: ev.name,
      venue: ev.venue,
      category: ev.category,
      date_time: toLocalInputValue(ev.date_time),
      ticket_price: String(ev.ticket_price),
      seats_available: String(ev.seats_available),
    });
  };

  const resetForm = () => {
    setEditingId(null);
    setEditingEvent(null);
    setForm(EMPTY_FORM);
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (submitting) return;

    if (editingId && editingEvent) {
      // Submit only modified metadata fields; inventory changes use atomic Add Seats.
      const updates = {};
      if (form.event_code.trim().toUpperCase() !== editingEvent.event_code) {
        updates.event_code = form.event_code;
      }
      if (form.name.trim() !== editingEvent.name) {
        updates.name = form.name;
      }
      if (form.venue.trim() !== editingEvent.venue) {
        updates.venue = form.venue;
      }
      if (form.category !== editingEvent.category) {
        updates.category = form.category;
      }
      if (form.date_time !== toLocalInputValue(editingEvent.date_time)) {
        updates.date_time = new Date(form.date_time).toISOString();
      }
      if (Number(form.ticket_price) !== Number(editingEvent.ticket_price)) {
        updates.ticket_price = Number(form.ticket_price);
      }

      if (Object.keys(updates).length === 0) {
        resetForm();
        return;
      }

      const ok = await onUpdateEvent(editingId, updates);
      if (ok) {
        resetForm();
      }
      return;
    }

    const payload = {
      event_code: form.event_code,
      name: form.name,
      venue: form.venue,
      category: form.category,
      date_time: new Date(form.date_time).toISOString(),
      ticket_price: Number(form.ticket_price),
      seats_available: Number(form.seats_available),
    };

    const ok = await onCreateEvent(payload);
    if (ok) {
      resetForm();
    }
  };

  const handleAddSeatsSubmit = async (eventId) => {
    if (pendingRowId === eventId) return;
    setSeatError("");
    const raw = seatInputs[eventId];
    const seats = raw === undefined || raw === "" ? 25 : Number(raw);
    if (!Number.isInteger(seats) || seats < 1) {
      setSeatError("Seats to add must be a positive whole number.");
      return;
    }
    setPendingRowId(eventId);
    try {
      const ok = await onAddSeats(eventId, seats);
      if (ok) {
        setSeatInputs((prev) => ({ ...prev, [eventId]: "" }));
      }
    } finally {
      setPendingRowId(null);
    }
  };

  const handleDeleteConfirm = async (eventId) => {
    if (pendingRowId === eventId) return;
    setPendingRowId(eventId);
    try {
      const ok = await onDeleteEvent(eventId);
      if (ok) {
        setConfirmDeleteId(null);
        if (editingId === eventId) {
          resetForm();
        }
      }
    } finally {
      setPendingRowId(null);
    }
  };

  return (
    <section className="space-y-8">
      <div>
        <h1 className="text-2xl sm:text-3xl font-extrabold text-white">
          Admin Event Studio
        </h1>
        <p className="text-sm text-slate-400 mt-1">
          Create new events, update event details, remove eligible listings, and allocate additional seat inventory.
        </p>
      </div>

      <form onSubmit={handleSubmit} className="glass-panel rounded-2xl p-5 sm:p-6 space-y-5">
        <div className="flex items-center justify-between gap-2">
          <h2 className="text-lg font-bold text-white flex items-center gap-2">
            <PlusCircle className="w-5 h-5 text-indigo-400" />
            {editingId ? "Edit Event Details" : "Create New Event"}
          </h2>
          {editingId && (
            <button
              type="button"
              onClick={resetForm}
              className="text-xs font-semibold text-slate-400 hover:text-white cursor-pointer"
            >
              Cancel Editing
            </button>
          )}
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          <div>
            <label htmlFor="admin-event-code" className="block text-xs text-slate-300 mb-1">
              Event Code
            </label>
            <input
              id="admin-event-code"
              type="text"
              required
              minLength={2}
              value={form.event_code}
              onChange={(e) => setForm({ ...form, event_code: e.target.value })}
              placeholder="CON-2027-99"
              className="w-full px-3 py-2 rounded-xl bg-slate-900 border border-slate-700 text-sm text-white"
            />
          </div>
          <div>
            <label htmlFor="admin-event-name" className="block text-xs text-slate-300 mb-1">
              Event Name
            </label>
            <input
              id="admin-event-name"
              type="text"
              required
              minLength={2}
              value={form.name}
              onChange={(e) => setForm({ ...form, name: e.target.value })}
              placeholder="Indie Music Festival"
              className="w-full px-3 py-2 rounded-xl bg-slate-900 border border-slate-700 text-sm text-white"
            />
          </div>
          <div>
            <label htmlFor="admin-event-venue" className="block text-xs text-slate-300 mb-1">
              Venue
            </label>
            <input
              id="admin-event-venue"
              type="text"
              required
              minLength={2}
              value={form.venue}
              onChange={(e) => setForm({ ...form, venue: e.target.value })}
              placeholder="JLN Stadium, New Delhi"
              className="w-full px-3 py-2 rounded-xl bg-slate-900 border border-slate-700 text-sm text-white"
            />
          </div>
          <div>
            <label htmlFor="admin-event-category" className="block text-xs text-slate-300 mb-1">
              Category
            </label>
            <select
              id="admin-event-category"
              value={form.category}
              onChange={(e) => setForm({ ...form, category: e.target.value })}
              className="w-full px-3 py-2 rounded-xl bg-slate-900 border border-slate-700 text-sm text-white"
            >
              <option value="concert">Concert</option>
              <option value="conference">Conference</option>
              <option value="sports">Sports</option>
              <option value="theatre">Theatre</option>
            </select>
          </div>
          <div>
            <label htmlFor="admin-event-datetime" className="block text-xs text-slate-300 mb-1">
              Date & Time
            </label>
            <input
              id="admin-event-datetime"
              type="datetime-local"
              required
              value={form.date_time}
              onChange={(e) => setForm({ ...form, date_time: e.target.value })}
              className="w-full px-3 py-2 rounded-xl bg-slate-900 border border-slate-700 text-sm text-white"
            />
          </div>
          <div>
            <label htmlFor="admin-event-price" className="block text-xs text-slate-300 mb-1">
              Ticket Price (₹)
            </label>
            <input
              id="admin-event-price"
              type="number"
              min="0"
              step="0.01"
              required
              value={form.ticket_price}
              onChange={(e) => setForm({ ...form, ticket_price: e.target.value })}
              placeholder="1499"
              className="w-full px-3 py-2 rounded-xl bg-slate-900 border border-slate-700 text-sm text-white"
            />
          </div>
          <div>
            <label htmlFor="admin-event-seats" className="block text-xs text-slate-300 mb-1">
              {editingId ? "Seats Available (use Add Seats)" : "Seats Available"}
            </label>
            <input
              id="admin-event-seats"
              type="number"
              min="0"
              step="1"
              required={!editingId}
              disabled={Boolean(editingId)}
              value={form.seats_available}
              onChange={(e) => setForm({ ...form, seats_available: e.target.value })}
              placeholder="150"
              className="w-full px-3 py-2 rounded-xl bg-slate-900 border border-slate-700 text-sm text-white disabled:opacity-50 disabled:cursor-not-allowed"
            />
          </div>
          <div className="flex items-end">
            <button
              type="submit"
              disabled={submitting}
              className="w-full py-2.5 px-4 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white text-sm font-semibold transition cursor-pointer disabled:opacity-60 disabled:cursor-not-allowed"
            >
              {submitting
                ? "Saving..."
                : editingId
                ? "Save Changes"
                : "Publish Event"}
            </button>
          </div>
        </div>
      </form>

      <div className="glass-panel rounded-2xl overflow-hidden">
        <div className="px-6 py-4 border-b border-slate-800 flex flex-wrap items-center justify-between gap-2">
          <h2 className="font-bold text-white">Manage All Events ({events.length})</h2>
          {seatError && (
            <span role="alert" className="text-xs text-rose-300">
              {seatError}
            </span>
          )}
        </div>

        <div className="divide-y divide-slate-800/80">
          {events.map((ev) => {
            const isRowBusy = pendingRowId === ev.id;
            return (
              <div
                key={ev.id}
                className="p-5 flex flex-col lg:flex-row lg:items-center justify-between gap-4 hover:bg-slate-900/40 transition"
              >
                <div className="space-y-1 min-w-0">
                  <div className="flex flex-wrap items-center gap-2">
                    <span className="text-xs font-mono bg-slate-800 text-indigo-300 px-2 py-0.5 rounded">
                      {ev.event_code}
                    </span>
                    <span className="text-xs uppercase text-slate-400 font-semibold">
                      {ev.category}
                    </span>
                  </div>
                  <h3 className="font-bold text-white truncate">{ev.name}</h3>
                  <p className="text-xs text-slate-400">
                    {ev.venue} • {formatEventDate(ev.date_time)} •{" "}
                    <strong className="text-slate-200">{formatCurrency(ev.ticket_price)}</strong> •{" "}
                    <strong className="text-emerald-400">{ev.seats_available} seats</strong>
                  </p>
                </div>

                <div className="flex flex-wrap items-center gap-2.5">
                  <div className="flex items-center gap-1.5 bg-slate-900 border border-slate-700/80 rounded-xl p-1">
                    <input
                      type="number"
                      min="1"
                      step="1"
                      placeholder="+25"
                      disabled={isRowBusy}
                      aria-label={`Add seats for ${ev.name}`}
                      value={seatInputs[ev.id] ?? ""}
                      onChange={(e) =>
                        setSeatInputs((prev) => ({ ...prev, [ev.id]: e.target.value }))
                      }
                      className="w-16 px-2 py-1 bg-transparent text-sm text-white focus:outline-none"
                    />
                    <button
                      type="button"
                      disabled={isRowBusy}
                      onClick={() => handleAddSeatsSubmit(ev.id)}
                      className="inline-flex items-center gap-1 px-2.5 py-1.5 rounded-lg bg-emerald-600 hover:bg-emerald-500 text-xs font-semibold text-white cursor-pointer disabled:opacity-60"
                    >
                      <Armchair className="w-3.5 h-3.5" />
                      Add Seats
                    </button>
                  </div>

                  <button
                    type="button"
                    disabled={isRowBusy}
                    onClick={() => handleEditClick(ev)}
                    className="inline-flex items-center gap-1.5 px-3 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-xs font-semibold text-slate-200 cursor-pointer disabled:opacity-60"
                  >
                    <Pencil className="w-3.5 h-3.5" />
                    Edit
                  </button>

                  {confirmDeleteId === ev.id ? (
                    <div className="flex items-center gap-1.5">
                      <button
                        type="button"
                        disabled={isRowBusy}
                        onClick={() => handleDeleteConfirm(ev.id)}
                        className="px-3 py-2 rounded-xl bg-rose-600 hover:bg-rose-500 text-xs font-semibold text-white cursor-pointer disabled:opacity-60"
                      >
                        {isRowBusy ? "Deleting..." : "Confirm Delete"}
                      </button>
                      <button
                        type="button"
                        disabled={isRowBusy}
                        onClick={() => setConfirmDeleteId(null)}
                        className="px-2.5 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-xs font-semibold text-slate-300 cursor-pointer"
                      >
                        Keep
                      </button>
                    </div>
                  ) : (
                    <button
                      type="button"
                      disabled={isRowBusy}
                      onClick={() => setConfirmDeleteId(ev.id)}
                      className="inline-flex items-center gap-1.5 px-3 py-2 rounded-xl bg-rose-600/20 hover:bg-rose-600/35 border border-rose-500/30 text-xs font-semibold text-rose-300 cursor-pointer disabled:opacity-60"
                    >
                      <Trash2 className="w-3.5 h-3.5" />
                      Delete
                    </button>
                  )}
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </section>
  );
}
