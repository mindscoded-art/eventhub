import { useCallback, useEffect, useRef, useState } from "react";
import { Sparkles, CheckCircle2, AlertCircle } from "lucide-react";
import { api } from "./api/client";
import { AuthView } from "./components/AuthView";
import { Navbar } from "./components/Navbar";
import { SearchFilterBar } from "./components/SearchFilterBar";
import { EventCard } from "./components/EventCard";
import { BookTicketsModal } from "./components/BookTicketsModal";
import { MyBookingsView } from "./components/MyBookingsView";
import { AdminStudioView } from "./components/AdminStudioView";

const INITIAL_FILTERS = {
  name: "",
  venue: "",
  category: "",
  min_price: "",
  max_price: "",
  start_date: "",
  end_date: "",
};

const TOKEN_STORAGE_KEY = "eventhub_token";

function buildSearchQuery(rawFilters) {
  return {
    ...rawFilters,
    start_date: rawFilters.start_date
      ? new Date(rawFilters.start_date).toISOString()
      : "",
    end_date: rawFilters.end_date
      ? new Date(rawFilters.end_date).toISOString()
      : "",
  };
}

export function App() {
  const [token, setToken] = useState(() => localStorage.getItem(TOKEN_STORAGE_KEY) || "");
  const [user, setUser] = useState(null);
  const [authLoading, setAuthLoading] = useState(false);
  const [authError, setAuthError] = useState("");

  const [activeTab, setActiveTab] = useState("events");
  const [events, setEvents] = useState([]);
  const [adminEvents, setAdminEvents] = useState([]);
  const [bookings, setBookings] = useState([]);
  const [filters, setFilters] = useState(INITIAL_FILTERS);
  const filtersRef = useRef(INITIAL_FILTERS);

  const [eventsLoading, setEventsLoading] = useState(false);
  const [bookingsLoading, setBookingsLoading] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [cancellingId, setCancellingId] = useState(null);

  const [selectedEvent, setSelectedEvent] = useState(null);
  const [bookingError, setBookingError] = useState("");
  const [toast, setToast] = useState(null);

  const updateFilters = useCallback((nextFilters) => {
    filtersRef.current = nextFilters;
    setFilters(nextFilters);
  }, []);

  const showToast = useCallback((type, message) => {
    setToast({ type, message });
    setTimeout(() => {
      setToast((current) => (current?.message === message ? null : current));
    }, 4500);
  }, []);

  const handleLogout = useCallback((reason = "") => {
    localStorage.removeItem(TOKEN_STORAGE_KEY);
    setToken("");
    setUser(null);
    setEvents([]);
    setAdminEvents([]);
    setBookings([]);
    setSelectedEvent(null);
    setBookingError("");
    setToast(null);
    updateFilters(INITIAL_FILTERS);
    setActiveTab("events");
    setAuthError(reason);
  }, [updateFilters]);

  const handleRequestError = useCallback(
    (err, { setInlineError } = {}) => {
      if (err?.status === 401) {
        handleLogout("Your session has expired. Please sign in again.");
        return;
      }
      if (setInlineError) {
        setInlineError(err.message);
      }
      showToast("error", err.message);
    },
    [handleLogout, showToast]
  );

  const fetchFilteredEvents = useCallback(async (activeToken, activeFilters) => {
    const query = buildSearchQuery(activeFilters);
    const hasAnyFilter = Object.values(query).some((val) => val !== "");
    return hasAnyFilter
      ? api.searchEvents(activeToken, query)
      : api.listEvents(activeToken, false);
  }, []);

  const loadDashboardData = useCallback(
    async (activeToken, currentUser, activeFilters = filtersRef.current) => {
      setEventsLoading(true);
      setBookingsLoading(true);
      try {
        const [upcomingList, myBookings] = await Promise.all([
          fetchFilteredEvents(activeToken, activeFilters),
          api.getMyBookings(activeToken),
        ]);
        setEvents(upcomingList);
        setBookings(myBookings);

        if (currentUser?.role === "admin") {
          const allList = await api.listEvents(activeToken, true);
          setAdminEvents(allList);
        }
      } catch (err) {
        handleRequestError(err);
      } finally {
        setEventsLoading(false);
        setBookingsLoading(false);
      }
    },
    [fetchFilteredEvents, handleRequestError]
  );

  useEffect(() => {
    if (!token) return;
    let cancelled = false;
    (async () => {
      try {
        const profile = await api.getMe(token);
        if (!cancelled) {
          setUser(profile);
          await loadDashboardData(token, profile, filtersRef.current);
        }
      } catch (err) {
        if (!cancelled) {
          handleLogout(
            err?.status === 401 ? "Your session has expired. Please sign in again." : ""
          );
        }
      }
    })();
    return () => {
      cancelled = true;
    };
  }, [token, loadDashboardData, handleLogout]);

  const handleLogin = async (credentials) => {
    if (authLoading) return;
    setAuthLoading(true);
    setAuthError("");
    try {
      const data = await api.login(credentials);
      localStorage.setItem(TOKEN_STORAGE_KEY, data.access_token);
      setToken(data.access_token);
      setUser(data.user);
      showToast("success", `Welcome back, ${data.user.full_name}!`);
    } catch (err) {
      setAuthError(err.message);
    } finally {
      setAuthLoading(false);
    }
  };

  const handleRegister = async (payload) => {
    if (authLoading) return false;
    setAuthLoading(true);
    setAuthError("");
    try {
      await api.register(payload);
      return true;
    } catch (err) {
      setAuthError(err.message);
      return false;
    } finally {
      setAuthLoading(false);
    }
  };

  const handleSearch = async (overrideFilters = filters) => {
    setEventsLoading(true);
    try {
      const results = await fetchFilteredEvents(token, overrideFilters);
      setEvents(results);
    } catch (err) {
      handleRequestError(err);
    } finally {
      setEventsLoading(false);
    }
  };

  const handleResetFilters = async () => {
    updateFilters(INITIAL_FILTERS);
    await handleSearch(INITIAL_FILTERS);
  };

  const handleBookTickets = async (eventId, tickets) => {
    if (submitting) return false;
    setSubmitting(true);
    setBookingError("");
    try {
      await api.bookTickets(token, eventId, tickets);
      showToast("success", `Successfully booked ${tickets} ticket(s)!`);
      await loadDashboardData(token, user, filtersRef.current);
      return true;
    } catch (err) {
      handleRequestError(err, { setInlineError: setBookingError });
      if (err?.status !== 401) {
        await loadDashboardData(token, user, filtersRef.current);
      }
      return false;
    } finally {
      setSubmitting(false);
    }
  };

  const handleCancelBooking = async (bookingId) => {
    if (cancellingId !== null) return;
    setCancellingId(bookingId);
    try {
      await api.cancelBooking(token, bookingId);
      showToast("success", "Booking cancelled and seats restored.");
      await loadDashboardData(token, user, filtersRef.current);
    } catch (err) {
      handleRequestError(err);
    } finally {
      setCancellingId(null);
    }
  };

  const handleCreateEvent = async (payload) => {
    if (submitting) return false;
    setSubmitting(true);
    try {
      await api.createEvent(token, payload);
      showToast("success", "New event published!");
      await loadDashboardData(token, user, filtersRef.current);
      return true;
    } catch (err) {
      handleRequestError(err);
      return false;
    } finally {
      setSubmitting(false);
    }
  };

  const handleUpdateEvent = async (eventId, payload) => {
    if (submitting) return false;
    setSubmitting(true);
    try {
      await api.updateEvent(token, eventId, payload);
      showToast("success", "Event updated successfully!");
      await loadDashboardData(token, user, filtersRef.current);
      return true;
    } catch (err) {
      handleRequestError(err);
      return false;
    } finally {
      setSubmitting(false);
    }
  };

  const handleDeleteEvent = async (eventId) => {
    try {
      await api.deleteEvent(token, eventId);
      showToast("success", "Event deleted.");
      await loadDashboardData(token, user, filtersRef.current);
      return true;
    } catch (err) {
      handleRequestError(err);
      return false;
    }
  };

  const handleAddSeats = async (eventId, seats) => {
    try {
      await api.addSeats(token, eventId, seats);
      showToast("success", `Added ${seats} seats!`);
      await loadDashboardData(token, user, filtersRef.current);
      return true;
    } catch (err) {
      handleRequestError(err);
      return false;
    }
  };

  if (!token || !user) {
    return (
      <AuthView
        onLogin={handleLogin}
        onRegister={handleRegister}
        onClearError={() => setAuthError("")}
        loading={authLoading}
        error={authError}
      />
    );
  }

  const totalSeatsLeft = events.reduce((sum, ev) => sum + ev.seats_available, 0);

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 overflow-x-hidden">
      <Navbar
        user={user}
        activeTab={activeTab}
        onTabChange={setActiveTab}
        onLogout={() => handleLogout("")}
      />

      {toast && (
        <div className="fixed bottom-5 right-5 z-50 max-w-sm">
          <div
            role="status"
            className={`flex items-center gap-2.5 px-4 py-3 rounded-2xl shadow-2xl border text-sm font-medium ${
              toast.type === "success"
                ? "bg-emerald-950/95 border-emerald-500/40 text-emerald-200"
                : "bg-rose-950/95 border-rose-500/40 text-rose-200"
            }`}
          >
            {toast.type === "success" ? (
              <CheckCircle2 className="w-4 h-4 text-emerald-400 shrink-0" />
            ) : (
              <AlertCircle className="w-4 h-4 text-rose-400 shrink-0" />
            )}
            <span>{toast.message}</span>
          </div>
        </div>
      )}

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-8">
        {activeTab === "events" && (
          <>
            <section className="relative overflow-hidden rounded-3xl bg-gradient-to-br from-indigo-950/80 via-slate-900 to-slate-950 border border-indigo-500/20 p-6 sm:p-8 flex flex-col lg:flex-row lg:items-center justify-between gap-6">
              <div className="space-y-2 max-w-2xl">
                <span className="inline-flex items-center gap-1.5 text-xs font-semibold uppercase tracking-wider text-indigo-300">
                  <Sparkles className="w-3.5 h-3.5" />
                  Upcoming Live Experiences
                </span>
                <h1 className="text-2xl sm:text-4xl font-extrabold text-white">
                  Discover & Book Events Near You
                </h1>
                <p className="text-sm sm:text-base text-slate-300">
                  Real-time seat availability, instant ticket confirmation, and flexible cancellation before showtime.
                </p>
              </div>

              <div className="flex gap-3 shrink-0">
                <div className="glass-panel rounded-2xl px-5 py-3 text-center">
                  <p className="text-[11px] uppercase tracking-wider text-slate-400">
                    Upcoming
                  </p>
                  <p className="text-2xl font-extrabold text-white">{events.length}</p>
                </div>
                <div className="glass-panel rounded-2xl px-5 py-3 text-center">
                  <p className="text-[11px] uppercase tracking-wider text-slate-400">
                    Open Seats
                  </p>
                  <p className="text-2xl font-extrabold text-emerald-400">
                    {totalSeatsLeft}
                  </p>
                </div>
              </div>
            </section>

            <SearchFilterBar
              filters={filters}
              onChange={updateFilters}
              onSearch={() => handleSearch(filters)}
              onReset={handleResetFilters}
              loading={eventsLoading}
            />

            {eventsLoading ? (
              <div className="glass-panel rounded-2xl p-12 text-center text-slate-400">
                Loading upcoming events...
              </div>
            ) : events.length === 0 ? (
              <div className="glass-panel rounded-2xl p-12 text-center space-y-2">
                <p className="text-lg font-semibold text-white">No matching upcoming events</p>
                <p className="text-sm text-slate-400">
                  Try clearing or adjusting your search filters.
                </p>
              </div>
            ) : (
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
                {events.map((ev) => (
                  <EventCard
                    key={ev.id}
                    event={ev}
                    onBookClick={(selected) => {
                      setBookingError("");
                      setSelectedEvent(selected);
                    }}
                  />
                ))}
              </div>
            )}
          </>
        )}

        {activeTab === "bookings" && (
          <MyBookingsView
            bookings={bookings}
            loading={bookingsLoading}
            onCancelBooking={handleCancelBooking}
            cancellingId={cancellingId}
          />
        )}

        {activeTab === "admin" && user.role === "admin" && (
          <AdminStudioView
            events={adminEvents}
            onCreateEvent={handleCreateEvent}
            onUpdateEvent={handleUpdateEvent}
            onDeleteEvent={handleDeleteEvent}
            onAddSeats={handleAddSeats}
            submitting={submitting}
          />
        )}
      </main>

      <BookTicketsModal
        event={selectedEvent}
        onClose={() => {
          setBookingError("");
          setSelectedEvent(null);
        }}
        onConfirm={handleBookTickets}
        submitting={submitting}
        apiError={bookingError}
      />
    </div>
  );
}

export default App;
