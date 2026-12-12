import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import "./index.css";

const API = "http://127.0.0.1:8000";
const TOKEN_KEY = "event_token";
const NAME_KEY = "event_user";
const ROLE_KEY = "event_role";

let onUnauthorized = () => { };

async function apiRequest(path, token = "", options = {}) {
  const response = await fetch(`${API}${path}`, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...(options.headers || {}),
    },
  }).catch(() => {
    throw new Error("Cannot reach the server. Check that the backend is running.");
  });

  if (response.status === 204) return null;
  const data = await response.json().catch(() => ({}));

  if (!response.ok) {
    if (response.status === 401 && token) onUnauthorized();
    let message = data.detail || data.message || "Something went wrong.";
    if (Array.isArray(message)) message = message.map((i) => i.msg).join(", ");
    throw new Error(message);
  }
  return data;
}

const eventDate = (e) => new Date(`${e.event_date}T${e.event_time || "23:59"}`);
const isPast = (e) => eventDate(e) < new Date();
const money = (v) => `₹${Number(v || 0).toLocaleString("en-IN")}`;

function formatDate(date, time) {
  if (!date) return "Date not available";
  return new Date(`${date}T${time || "00:00"}`).toLocaleString("en-IN", {
    day: "numeric", month: "short", year: "numeric", hour: "numeric", minute: "2-digit",
  });
}

function dateParts(e) {
  const d = new Date(`${e.event_date}T${e.event_time || "00:00"}`);
  return {
    day: d.toLocaleString("en-IN", { day: "2-digit" }),
    month: d.toLocaleString("en-IN", { month: "short" }),
    time: d.toLocaleString("en-IN", { hour: "numeric", minute: "2-digit" }),
  };
}

function timeLeft(e) {
  const diff = eventDate(e) - new Date();
  if (diff <= 0) return "Ended";
  const days = Math.floor(diff / 864e5);
  if (days >= 1) return `In ${days} day${days > 1 ? "s" : ""}`;
  const hrs = Math.floor(diff / 36e5);
  return hrs >= 1 ? `In ${hrs} hr` : "Starting soon";
}

function getStatus(e) {
  if (isPast(e)) return { label: "Ended", tone: "past" };
  const left = Number(e.available_seats);
  if (left <= 0) return { label: "Sold out", tone: "sold" };
  if (left <= 10) return { label: `Only ${left} left`, tone: "fast" };
  return { label: "Open", tone: "open" };
}

const CONFETTI = Array.from({ length: 22 }, (_, i) => ({
  x: (i * 37) % 100, d: (i % 6) * 0.08, c: ["#5b3cf0", "#12b886", "#f0a24c", "#e0719f", "#3aa5b8"][i % 5], r: (i * 53) % 360,
}));

/** Downloads an .ics file so the event can be added to any calendar app (assumes a 2-hour duration). */
function addToCalendar(ev) {
  const start = new Date(`${ev.event_date}T${ev.event_time || "00:00"}`);
  const end = new Date(start.getTime() + 2 * 36e5);
  const fmt = (d) => d.toISOString().replace(/[-:]/g, "").split(".")[0] + "Z";
  const ics = ["BEGIN:VCALENDAR", "VERSION:2.0", "BEGIN:VEVENT", `UID:evently-${ev.id}@evently`, `DTSTAMP:${fmt(new Date())}`,
    `DTSTART:${fmt(start)}`, `DTEND:${fmt(end)}`, `SUMMARY:${ev.name}`, `LOCATION:${ev.venue}`, "END:VEVENT", "END:VCALENDAR"].join("\r\n");
  const a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob([ics], { type: "text/calendar" }));
  a.download = `${ev.name.replace(/\W+/g, "-")}.ics`;
  a.click();
  URL.revokeObjectURL(a.href);
}

function CountUp({ value, prefix = "", suffix = "" }) {
  const [n, setN] = useState(0);
  useEffect(() => {
    let raf, t0;
    const to = Number(value) || 0;
    const tick = (ts) => {
      t0 ??= ts;
      const p = Math.min(1, (ts - t0) / 900);
      setN(Math.round(to * (1 - Math.pow(1 - p, 3))));
      if (p < 1) raf = requestAnimationFrame(tick);
    };
    raf = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(raf);
  }, [value]);
  return <>{prefix}{n.toLocaleString("en-IN")}{suffix}</>;
}

/** upcoming | past | cancelled */
function bookingKind(b) {
  if (b.status === "cancelled") return "cancelled";
  const ev = b.event || b;
  return ev.event_date && isPast(ev) ? "past" : "upcoming";
}

const EMPTY_FORM = {
  code: "", name: "", venue: "", category: "Technology",
  event_date: "", event_time: "", ticket_price: "499", total_seats: "100",
};

function useDebounced(value, delay = 350) {
  const [v, setV] = useState(value);
  useEffect(() => {
    const t = setTimeout(() => setV(value), delay);
    return () => clearTimeout(t);
  }, [value, delay]);
  return v;
}

function Modal({ children, onClose, label }) {
  useEffect(() => {
    const onKey = (e) => e.key === "Escape" && onClose();
    window.addEventListener("keydown", onKey);
    document.body.style.overflow = "hidden";
    return () => {
      window.removeEventListener("keydown", onKey);
      document.body.style.overflow = "";
    };
  }, [onClose]);

  return (
    <div className="overlay" onMouseDown={onClose}>
      <div className="modal" role="dialog" aria-modal="true" aria-label={label} onMouseDown={(e) => e.stopPropagation()}>
        <button className="modal-x" onClick={onClose} aria-label="Close">×</button>
        {children}
      </div>
    </div>
  );
}

function SkeletonGrid() {
  return (
    <div className="event-grid">
      {[0, 1, 2, 3, 4, 5].map((i) => (
        <div className="event-card skeleton-card" key={i}>
          <div className="sk sk-art" />
          <div className="sk sk-line w60" />
          <div className="sk sk-line" />
          <div className="sk sk-line w40" />
        </div>
      ))}
    </div>
  );
}

function App() {
  const [token, setToken] = useState(() => localStorage.getItem(TOKEN_KEY) || "");
  const [userName, setUserName] = useState(() => localStorage.getItem(NAME_KEY) || "");
  const [userRole, setUserRole] = useState(() => localStorage.getItem(ROLE_KEY) || "user");
  const [authMode, setAuthMode] = useState("login");
  const [authForm, setAuthForm] = useState({ name: "", email: "", password: "" });
  const [showPass, setShowPass] = useState(false);
  const [authLoading, setAuthLoading] = useState(false);
  const [authError, setAuthError] = useState("");

  const [activeTab, setActiveTab] = useState("events");
  const [events, setEvents] = useState([]);
  const [bookings, setBookings] = useState([]);
  const [loading, setLoading] = useState(false);

  const [search, setSearch] = useState("");
  const [category, setCategory] = useState("");
  const [sort, setSort] = useState("date");
  const [hidePast, setHidePast] = useState(true);
  const [dateRange, setDateRange] = useState("any");
  const [maxPrice, setMaxPrice] = useState(null);
  const [onlyAvailable, setOnlyAvailable] = useState(false);
  const [bookingSearch, setBookingSearch] = useState("");
  const [adminSearch, setAdminSearch] = useState("");
  const [adminFilter, setAdminFilter] = useState("all");
  const debouncedSearch = useDebounced(search);

  const [toasts, setToasts] = useState([]);
  const toastId = useRef(0);

  const [selected, setSelected] = useState(null);
  const [qty, setQty] = useState(1);
  const [booking, setBooking] = useState({ state: "idle", result: null });
  const [bookingFilter, setBookingFilter] = useState("all");
  const [confirm, setConfirm] = useState(null);
  const [busy, setBusy] = useState(false);
  const [ticketView, setTicketView] = useState(null);

  const [editingEventId, setEditingEventId] = useState(null);
  const [eventForm, setEventForm] = useState(EMPTY_FORM);
  const [seatInputs, setSeatInputs] = useState({});

  const toast = useCallback((message, type = "success") => {
    const id = ++toastId.current;
    setToasts((t) => [...t, { id, message, type }]);
    setTimeout(() => setToasts((t) => t.filter((x) => x.id !== id)), 4200);
  }, []);

  const logout = useCallback((silent) => {
    localStorage.removeItem(TOKEN_KEY);
    localStorage.removeItem(NAME_KEY);
    localStorage.removeItem(ROLE_KEY);

    setToken("");
    setUserName("");
    setUserRole("user");
    setEvents([]);
    setBookings([]);
    setActiveTab("events");
    if (silent === true) setAuthError("Your session expired. Please sign in again.");
  }, []);

  useEffect(() => { onUnauthorized = () => logout(true); }, [logout]);

  const loadEvents = useCallback(async () => {
    if (!token) return;
    setLoading(true);
    try {
      const data = await apiRequest("/api/events", token);
      setEvents(Array.isArray(data) ? data : data.events || []);
    } catch (err) {
      toast(err.message, "error");
    } finally {
      setLoading(false);
    }
  }, [token, toast]);

  const loadBookings = useCallback(async () => {
    if (!token) return;
    setLoading(true);
    try {
      const data = await apiRequest("/api/bookings/my", token);
      setBookings(Array.isArray(data) ? data : data.bookings || []);
    } catch (err) {
      toast(err.message, "error");
    } finally {
      setLoading(false);
    }
  }, [token, toast]);

  useEffect(() => {
    const timer = setTimeout(() => {
      loadEvents();
    }, 0);

    return () => clearTimeout(timer);
  }, [loadEvents]);

  useEffect(() => {
    if (!token || activeTab !== "bookings") return;

    const timer = setTimeout(() => {
      loadBookings();
    }, 0);

    return () => clearTimeout(timer);
  }, [token, activeTab, loadBookings]);


  const allCategories = useMemo(() => [...new Set(events.map((e) => e.category).filter(Boolean))].sort(), [events]);
  const priceCeil = useMemo(() => Math.max(500, Math.ceil(Math.max(0, ...events.map((e) => Number(e.ticket_price) || 0)) / 100) * 100), [events]);
  const maxPriceVal = maxPrice === null ? priceCeil : Math.min(maxPrice, priceCeil);

  const visibleEvents = useMemo(() => {
    const q = debouncedSearch.trim().toLowerCase();
    const now = new Date();
    const limit = { today: 1, week: 8, month: 31 }[dateRange];
    const cutoff = limit ? new Date(now.getFullYear(), now.getMonth(), now.getDate() + limit) : null;
    const sorters = {
      date: (a, b) => eventDate(a) - eventDate(b),
      price_low: (a, b) => a.ticket_price - b.ticket_price,
      price_high: (a, b) => b.ticket_price - a.ticket_price,
      seats: (a, b) => a.available_seats - b.available_seats,
    };
    return events
      .filter((e) => {
        if (hidePast && isPast(e)) return false;
        if (onlyAvailable && Number(e.available_seats) <= 0) return false;
        if (category && e.category !== category) return false;
        if (Number(e.ticket_price) > maxPriceVal) return false;
        if (cutoff && eventDate(e) >= cutoff) return false;
        return !q || [e.name, e.venue, e.category, e.code].some((v) => String(v || "").toLowerCase().includes(q));
      })
      .sort(sorters[sort]);
  }, [events, hidePast, sort, debouncedSearch, category, maxPriceVal, dateRange, onlyAvailable]);

  const activeFilters = [search, category, dateRange !== "any", maxPrice !== null && maxPrice < priceCeil, onlyAvailable, !hidePast].filter(Boolean).length;

  const bookingCounts = useMemo(() => {
    const c = { all: bookings.length, upcoming: 0, past: 0, cancelled: 0 };
    bookings.forEach((b) => { c[bookingKind(b)] += 1; });
    return c;
  }, [bookings]);

  const filteredBookings = useMemo(() => {
    const q = bookingSearch.trim().toLowerCase();
    return bookings
      .filter((b) => (bookingFilter === "all" || bookingKind(b) === bookingFilter) &&
        (!q || String((b.event || b).name || "").toLowerCase().includes(q) || String((b.event || b).venue || "").toLowerCase().includes(q)))
      .sort((a, b) => new Date(`${(b.event || b).event_date}T${(b.event || b).event_time || "00:00"}`) - new Date(`${(a.event || a).event_date}T${(a.event || a).event_time || "00:00"}`));
  }, [bookings, bookingFilter, bookingSearch]);

  const bookingStats = useMemo(() => {
    const active = bookings.filter((b) => b.status !== "cancelled");
    return {
      count: active.length,
      tickets: active.reduce((s, b) => s + Number(b.tickets || 0), 0),
      spent: active.reduce((s, b) => s + Number(b.total_amount || 0), 0),
    };
  }, [bookings]);

  const adminStats = useMemo(() => {
    const total = events.reduce((s, e) => s + Number(e.total_seats || 0), 0);
    const left = events.reduce((s, e) => s + Number(e.available_seats || 0), 0);
    const revenue = events.reduce((s, e) => s + (Number(e.total_seats || 0) - Number(e.available_seats || 0)) * Number(e.ticket_price || 0), 0);
    return {
      events: events.length, upcoming: events.filter((e) => !isPast(e)).length,
      sold: total - left, revenue, occupancy: total ? Math.round(((total - left) / total) * 100) : 0,
    };
  }, [events]);

  async function handleAuth(e) {
    e.preventDefault();
    setAuthError("");
    setAuthLoading(true);
    try {
      if (authMode === "register") {
        await apiRequest("/api/auth/register", "", { method: "POST", body: JSON.stringify(authForm) });
        toast("Account created. Sign in to continue.");
        setAuthMode("login");
        setAuthForm((p) => ({ ...p, password: "" }));
        return;
      }
      const data = await apiRequest("/api/auth/login", "", {
        method: "POST",
        body: JSON.stringify({ email: authForm.email, password: authForm.password }),
      });
      const newToken = data.access_token || data.token;
      if (!newToken) throw new Error("Login worked but no access token was returned.");
      const name = data.name || data.user?.name || authForm.name || authForm.email.split("@")[0];
      localStorage.setItem(TOKEN_KEY, newToken);
      localStorage.setItem(NAME_KEY, name);

      const role = data.role || "user";
      localStorage.setItem(ROLE_KEY, role);
      setUserRole(role);

      setToken(newToken);
      setUserName(name);
      setAuthForm({ name: "", email: "", password: "" });
      toast(`Welcome back, ${name}!`);
    } catch (err) {
      setAuthError(err.message);
    } finally {
      setAuthLoading(false);
    }
  }

  function openBooking(event) {
    setSelected(event);
    setQty(1);
    setBooking({ state: "idle", result: null });
  }

  async function confirmBooking() {
    setBooking({ state: "loading", result: null });
    try {
      const data = await apiRequest(`/api/events/${selected.id}/bookings`, token, {
        method: "POST",
        body: JSON.stringify({ tickets: qty }),
      });
      setBooking({ state: "done", result: data || {} });
      loadEvents();
    } catch (err) {
      setBooking({ state: "idle", result: null, error: err.message });
    }
  }

  async function runConfirm() {
    if (!confirm) return;
    setBusy(true);
    try {
      if (confirm.type === "cancel") {
        await apiRequest(`/api/bookings/${confirm.id}`, token, { method: "DELETE" });
        toast("Booking cancelled. Your seats were released.");
        await Promise.all([loadBookings(), loadEvents()]);
      } else {
        await apiRequest(`/api/admin/events/${confirm.id}`, token, { method: "DELETE" });
        toast("Event deleted.");
        await loadEvents();
      }
      setConfirm(null);
    } catch (err) {
      toast(err.message, "error");
      setConfirm(null);
    } finally {
      setBusy(false);
    }
  }

  const updateForm = (field, value) => setEventForm((p) => ({ ...p, [field]: value }));

  function resetForm() {
    setEditingEventId(null);
    setEventForm(EMPTY_FORM);
  }

  function editEvent(event) {
    setEditingEventId(event.id);
    setEventForm({
      code: event.code || "", name: event.name || "", venue: event.venue || "",
      category: event.category || "Technology", event_date: event.event_date || "",
      event_time: event.event_time || "", ticket_price: String(event.ticket_price ?? 0),
      total_seats: String(event.total_seats ?? 1),
    });
    window.scrollTo({ top: 0, behavior: "smooth" });
  }

  async function saveEvent(e) {
    e.preventDefault();
    const payload = { ...eventForm, ticket_price: Number(eventForm.ticket_price), total_seats: Number(eventForm.total_seats) };
    setBusy(true);
    try {
      if (editingEventId) {
        await apiRequest(`/api/admin/events/${editingEventId}`, token, { method: "PUT", body: JSON.stringify(payload) });
        toast("Event updated.");
      } else {
        await apiRequest("/api/admin/events", token, { method: "POST", body: JSON.stringify(payload) });
        toast("Event created.");
      }
      resetForm();
      await loadEvents();
    } catch (err) {
      toast(err.message, "error");
    } finally {
      setBusy(false);
    }
  }

  async function addSeats(eventId, override) {
    const seats = Number(override ?? seatInputs[eventId]);
    if (!Number.isInteger(seats) || seats <= 0) return toast("Enter a whole number greater than 0.", "error");
    try {
      await apiRequest(`/api/admin/events/${eventId}/seats`, token, { method: "POST", body: JSON.stringify({ seats }) });
      setSeatInputs((p) => ({ ...p, [eventId]: "" }));
      toast(`${seats} seats added.`);
      await loadEvents();
    } catch (err) {
      toast(err.message, "error");
    }
  }

  const clearFilters = () => { setSearch(""); setCategory(""); setSort("date"); setDateRange("any"); setMaxPrice(null); setOnlyAvailable(false); setHidePast(true); };

  /* ---------- AUTH SCREEN ---------- */
  if (!token) {
    return (
      <main className="auth-page">
        <section className="auth-brand">
          <div className="brand-logo"><span className="logo-mark">E</span> Evently</div>
          <div className="auth-hero">
            <h1>Your next night out is one tap away.</h1>
            <p>Browse live events, pick your seats and get a confirmed booking in seconds.</p>
            <div className="ticket-preview" aria-hidden="true">
              <div className="tp-main">
                <small>Sat, 20 Dec · 7:30 PM</small>
                <strong>Midnight Jazz Sessions</strong>
                <span>Bhopal · Admit 2</span>
              </div>
              <div className="tp-stub"><b>₹799</b><i /></div>
            </div>
          </div>
          <div className="auth-footer">Secure bookings. Instant confirmation.</div>
        </section>

        <section className="auth-panel">
          <div className="auth-card">
            <div className="mobile-brand"><div className="brand-logo"><span className="logo-mark">E</span> Evently</div></div>
            <div className="auth-heading">
              <h2>{authMode === "login" ? "Sign in to Evently" : "Create your account"}</h2>
              <p>{authMode === "login" ? "Pick up where you left off." : "It takes less than a minute."}</p>
            </div>

            {authError && <div className="inline-alert" role="alert">{authError}</div>}

            <form className="form-stack" onSubmit={handleAuth}>
              {authMode === "register" && (
                <label>Full name
                  <input required minLength={2} autoComplete="name" value={authForm.name} onChange={(e) => setAuthForm({ ...authForm, name: e.target.value })} placeholder="Your full name" />
                </label>
              )}
              <label>Email address
                <input required type="email" autoComplete="email" value={authForm.email} onChange={(e) => setAuthForm({ ...authForm, email: e.target.value })} placeholder="you@example.com" />
              </label>
              <label>Password
                <span className="pass-wrap">
                  <input required minLength={authMode === "register" ? 8 : 1} type={showPass ? "text" : "password"} autoComplete={authMode === "login" ? "current-password" : "new-password"} value={authForm.password} onChange={(e) => setAuthForm({ ...authForm, password: e.target.value })} placeholder={authMode === "register" ? "At least 8 characters" : "Enter your password"} />
                  <button type="button" className="pass-toggle" onClick={() => setShowPass((s) => !s)}>{showPass ? "Hide" : "Show"}</button>
                </span>
              </label>
              <button className="btn btn-primary btn-full" disabled={authLoading}>
                {authLoading ? <span className="btn-spin" /> : authMode === "login" ? "Sign in" : "Create account"}
              </button>
            </form>

            <div className="auth-switch">
              {authMode === "login" ? "New to Evently?" : "Already have an account?"}
              <button type="button" onClick={() => { setAuthError(""); setAuthMode(authMode === "login" ? "register" : "login"); }}>
                {authMode === "login" ? "Create an account" : "Sign in"}
              </button>
            </div>
          </div>
        </section>

        <ToastStack toasts={toasts} />
      </main>
    );
  }

  /* ---------- MAIN APP ---------- */
  const heading = {
    events: ["Find your next experience", "Live events near you, ready to book."],
    bookings: ["Your bookings", "Every reservation, in one place."],
    admin: ["Event management", "Create events and control seat availability."],
  }[activeTab];

  const total = selected ? Number(selected.ticket_price) * qty : 0;
  const aq = adminSearch.trim().toLowerCase();
  const adminList = events
    .filter((e) => {
      if (adminFilter === "upcoming" && isPast(e)) return false;
      if (adminFilter === "past" && !isPast(e)) return false;
      if (adminFilter === "low" && (isPast(e) || Number(e.available_seats) > 10)) return false;
      return !aq || [e.name, e.venue, e.code, e.category].some((v) => String(v || "").toLowerCase().includes(aq));
    })
    .sort((a, b) => eventDate(a) - eventDate(b));

  return (
    <div className="app-shell">
      <header className="topbar">
        <div className="topbar-inner">
          <button className="brand-logo brand-button" onClick={() => setActiveTab("events")}><span className="logo-mark">E</span> Evently</button>
          <nav className="main-nav">
            {[
              ["events", "Explore"],
              ["bookings", "My bookings"],
              ...(userRole === "admin" ? [["admin", "Admin"]] : []),
            ].map(([key, label]) => (
              <button
                key={key}
                className={activeTab === key ? "nav-link active" : "nav-link"}
                onClick={() => setActiveTab(key)}
              >
                {label}
              </button>
            ))}
          </nav>
          <div className="topbar-user">
            <div className="avatar">{(userName || "U").charAt(0).toUpperCase()}</div>
            <span className="user-label">{userName || "Evently user"}</span>
            <button className="btn btn-outline btn-small" onClick={() => logout()}>Sign out</button>
          </div>
        </div>
      </header>

      <main className="page-container">
        <div className="welcome-row">
          <div>
            <h1>{heading[0]}</h1>
            <p>{heading[1]}</p>
          </div>
          {activeTab === "bookings" && (
            <div className="stat-strip">
              <div><strong>{bookingStats.count}</strong><span>Active</span></div>
              <div><strong>{bookingStats.tickets}</strong><span>Tickets</span></div>
              <div><strong>{money(bookingStats.spent)}</strong><span>Spent</span></div>
            </div>
          )}
        </div>

        {activeTab === "events" && (
          <>
            <section className="hero-band">
              <div>
                <h2>Book in seconds. Cancel anytime.</h2>
                <p>Live seat counts and instant confirmation on every event.</p>
              </div>
              <div className="hero-stats">
                <div><strong><CountUp value={events.filter((e) => !isPast(e)).length} /></strong><span>Upcoming events</span></div>
                <div><strong><CountUp value={events.filter((e) => !isPast(e)).reduce((s, e) => s + Number(e.available_seats || 0), 0)} /></strong><span>Seats open</span></div>
                <div><strong><CountUp value={allCategories.length} /></strong><span>Categories</span></div>
              </div>
            </section>

            <section className="search-panel">
              <div className="search-controls">
                <label className="search-input-wrap">
                  <span className="icon-s">⌕</span>
                  <input value={search} onChange={(e) => setSearch(e.target.value)} placeholder="Search by name, venue, category or code" />
                  {search && <button className="clear-x" onClick={() => setSearch("")} aria-label="Clear search">×</button>}
                </label>
                <select value={sort} onChange={(e) => setSort(e.target.value)} aria-label="Sort events">
                  <option value="date">Soonest first</option>
                  <option value="price_low">Price: low to high</option>
                  <option value="price_high">Price: high to low</option>
                  <option value="seats">Fewest seats left</option>
                </select>
              </div>
              <div className="chip-row">
                <button className={!category ? "chip on" : "chip"} onClick={() => setCategory("")}>All</button>
                {allCategories.map((c) => (
                  <button key={c} className={category === c ? "chip on" : "chip"} onClick={() => setCategory(c)}>{c}</button>
                ))}
              </div>
              <div className="filter-row">
                <label className="field-inline">When
                  <select value={dateRange} onChange={(e) => setDateRange(e.target.value)}>
                    <option value="any">Any date</option>
                    <option value="today">Today</option>
                    <option value="week">Next 7 days</option>
                    <option value="month">Next 30 days</option>
                  </select>
                </label>
                <label className="field-inline range">Max price <b>{money(maxPriceVal)}</b>
                  <input type="range" min="0" max={priceCeil} step="50" value={maxPriceVal} onChange={(e) => setMaxPrice(Number(e.target.value))} />
                </label>
                <label className="switch"><input type="checkbox" checked={onlyAvailable} onChange={(e) => setOnlyAvailable(e.target.checked)} /><span className="track" /> Seats available</label>
                <label className="switch"><input type="checkbox" checked={hidePast} onChange={(e) => setHidePast(e.target.checked)} /><span className="track" /> Hide past</label>
                {activeFilters > 0 && <button className="link-btn" onClick={clearFilters}>Clear {activeFilters} filter{activeFilters > 1 ? "s" : ""}</button>}
              </div>
            </section>

            <div className="section-heading">
              <h2>{visibleEvents.length} event{visibleEvents.length !== 1 ? "s" : ""} {category ? `in ${category}` : "found"}</h2>
              <button className="btn btn-outline btn-small" onClick={loadEvents}>Refresh</button>
            </div>

            {loading && events.length === 0 ? <SkeletonGrid /> : visibleEvents.length === 0 ? (
              <div className="empty-state">
                <div className="empty-icon">⌕</div>
                <h3>No events match your filters</h3>
                <p>Loosen a filter or try a different search term.</p>
                <button className="btn btn-outline" onClick={clearFilters}>Clear all filters</button>
              </div>
            ) : (
              <div className={loading ? "event-grid is-loading" : "event-grid"}>
                {visibleEvents.map((event, index) => {
                  const status = getStatus(event);
                  const p = dateParts(event);
                  const sold = Number(event.total_seats) - Number(event.available_seats);
                  const pct = Math.min(100, Math.round((sold / Math.max(1, Number(event.total_seats))) * 100));
                  const disabled = status.tone === "past" || status.tone === "sold";
                  return (
                    <article className="event-card" key={event.id} style={{ "--i": Math.min(index, 8) }}>
                      <div className={`event-art art-${index % 5}`}>
                        <span className="date-block"><b>{p.day}</b>{p.month}</span>
                        <span className="category-pill">{event.category || "Event"}</span>
                        <span className={`status-pill status-${status.tone}`}>{status.label}</span>
                      </div>
                      <div className="event-content">
                        <h3>{event.name}</h3>
                        <p className="event-venue">{event.venue} · {p.time}</p>
                        <div className="seat-meter" title={`${pct}% booked`}>
                          <span style={{ width: `${pct}%` }} className={pct > 85 ? "hot" : ""} />
                        </div>
                        <div className="seat-text"><span>{event.available_seats} of {event.total_seats} seats left</span><span>{timeLeft(event)}</span></div>
                        <div className="event-foot">
                          <div className="price"><small>From</small><strong>{money(event.ticket_price)}</strong></div>
                          <button className="btn btn-primary" disabled={disabled} onClick={() => openBooking(event)}>
                            {status.tone === "past" ? "Event ended" : status.tone === "sold" ? "Sold out" : "Book tickets"}
                          </button>
                        </div>
                      </div>
                    </article>
                  );
                })}
              </div>
            )}
          </>
        )}

        {activeTab === "bookings" && (
          <>
            <div className="section-heading">
              <div className="chip-row nomargin">
                {[["all", "All"], ["upcoming", "Upcoming"], ["past", "Past"], ["cancelled", "Cancelled"]].map(([k, l]) => (
                  <button key={k} className={bookingFilter === k ? "chip on" : "chip"} onClick={() => setBookingFilter(k)}>{l} <em>{bookingCounts[k]}</em></button>
                ))}
              </div>
              <div className="bk-tools">
                <label className="search-input-wrap compact"><span className="icon-s">⌕</span>
                  <input value={bookingSearch} onChange={(e) => setBookingSearch(e.target.value)} placeholder="Search your bookings" />
                </label>
                <button className="btn btn-outline btn-small" onClick={loadBookings}>Refresh</button>
              </div>
            </div>

            {loading && bookings.length === 0 ? (
              <div className="booking-list">{[0, 1, 2].map((i) => <div key={i} className="sk sk-row" />)}</div>
            ) : filteredBookings.length === 0 ? (
              <div className="empty-state">
                <div className="empty-icon">🎟</div>
                <h3>{bookings.length === 0 ? "No bookings yet" : "Nothing in this view"}</h3>
                <p>{bookings.length === 0 ? "Pick an event and your tickets will show up here." : "Switch the filter to see your other bookings."}</p>
                <button className="btn btn-primary" onClick={() => setActiveTab("events")}>Explore events</button>
              </div>
            ) : (
              <div className="booking-list">
                {filteredBookings.map((b, i) => {
                  const kind = bookingKind(b);
                  const ev =
                    b.event ||
                    events.find((event) => Number(event.id) === Number(b.event_id)) ||
                    b;
                  const art = `art-${Number(b.event_id ?? ev.id ?? i) % 5}`;
                  const p = ev.event_date ? dateParts(ev) : null;
                  const badge = { upcoming: ["booking-confirmed", "Confirmed"], past: ["booking-past", "Attended"], cancelled: ["booking-cancelled", "Cancelled"] }[kind];
                  return (
                    <article className={`booking-card kind-${kind}`} key={b.id} style={{ "--i": Math.min(i, 8) }}>
                      <div className={`bk-date ${art}`}>{p ? <><b>{p.day}</b><span>{p.month}</span></> : <b>#</b>}</div>
                      <div className="booking-main">
                        <div className="bk-badges">
                          <span className={`booking-status ${badge[0]}`}>{badge[1]}</span>
                          {kind === "upcoming" && ev.event_date && <span className="bk-when">{timeLeft(ev)}</span>}
                        </div>
                        <h3>{ev.name || `Event #${b.event_id}`}</h3>
                        <p>{ev.venue || "Venue to be announced"} · {formatDate(ev.event_date, ev.event_time)}</p>
                      </div>
                      <div className="booking-stub">
                        <div><small>Tickets</small><b>{b.tickets}</b></div>
                        <div><small>Total</small><b>{money(b.total_amount)}</b></div>
                        <div><small>Ref</small><b>EVT-{String(b.id).padStart(5, "0")}</b></div>
                        <button
                          className="btn btn-primary btn-small"
                          onClick={() => setTicketView({ booking: b, event: ev, kind })}
                        >
                          View ticket
                        </button>
                        {kind === "upcoming" && (
                          <button className="btn btn-danger-outline btn-small" onClick={() => setConfirm({ type: "cancel", id: b.id, title: "Cancel this booking?", body: `${b.tickets} ticket${b.tickets !== 1 ? "s" : ""} for ${ev.name || "this event"} will be released back to the event.`, action: "Cancel booking" })}>Cancel</button>
                        )}
                      </div>
                    </article>
                  );
                })}
              </div>
            )}
          </>
        )}

        {activeTab === "admin" && (
          <>
            <div className="admin-stats">
              <div><strong><CountUp value={adminStats.events} /></strong><span>Total events</span></div>
              <div><strong><CountUp value={adminStats.upcoming} /></strong><span>Upcoming</span></div>
              <div><strong><CountUp value={adminStats.sold} /></strong><span>Seats booked</span></div>
              <div><strong><CountUp value={adminStats.revenue} prefix="₹" /></strong><span>Revenue</span></div>
              <div><strong><CountUp value={adminStats.occupancy} suffix="%" /></strong><span>Occupancy</span></div>
            </div>
            <div className="admin-layout">
              <section className="admin-form-card sticky-card">
                <div className="section-heading admin-form-heading">
                  <h2>{editingEventId ? "Update event" : "Create an event"}</h2>
                  {editingEventId && <span className="result-count">Editing</span>}
                </div>
                <form className="form-stack" onSubmit={saveEvent}>
                  <div className="form-row">
                    <label>Event code<input required value={eventForm.code} onChange={(e) => updateForm("code", e.target.value)} placeholder="EVT-001" /></label>
                    <label>Category<input required value={eventForm.category} onChange={(e) => updateForm("category", e.target.value)} placeholder="Technology" /></label>
                  </div>
                  <label>Event name<input required value={eventForm.name} onChange={(e) => updateForm("name", e.target.value)} placeholder="Event title" /></label>
                  <label>Venue<input required value={eventForm.venue} onChange={(e) => updateForm("venue", e.target.value)} placeholder="Venue or location" /></label>
                  <div className="form-row">
                    <label>Date<input required type="date" value={eventForm.event_date} onChange={(e) => updateForm("event_date", e.target.value)} /></label>
                    <label>Time<input required type="time" value={eventForm.event_time} onChange={(e) => updateForm("event_time", e.target.value)} /></label>
                  </div>
                  {eventForm.event_date && isPast({ event_date: eventForm.event_date, event_time: eventForm.event_time }) && (
                    <p className="field-hint">This date has already passed, so nobody will be able to book it.</p>
                  )}
                  <div className="form-row">
                    <label>Ticket price (₹)<input required type="number" min="0" value={eventForm.ticket_price} onChange={(e) => updateForm("ticket_price", e.target.value)} /></label>
                    <label>Total seats<input required type="number" min="1" value={eventForm.total_seats} onChange={(e) => updateForm("total_seats", e.target.value)} /></label>
                  </div>
                  <div className="mini-preview">
                    <div className="mini-art"><span className="category-pill">{eventForm.category || "Category"}</span></div>
                    <div>
                      <b>{eventForm.name || "Event name"}</b>
                      <p>{eventForm.venue || "Venue"} · {eventForm.event_date ? formatDate(eventForm.event_date, eventForm.event_time) : "Pick a date"}</p>
                      <strong>{money(eventForm.ticket_price)}</strong><span> · {eventForm.total_seats || 0} seats</span>
                    </div>
                  </div>
                  <div className="form-actions">
                    <button className="btn btn-primary" type="submit" disabled={busy}>{busy ? <span className="btn-spin" /> : editingEventId ? "Save changes" : "Create event"}</button>
                    {editingEventId && <button className="btn btn-outline" type="button" onClick={resetForm}>Cancel edit</button>}
                  </div>
                </form>
              </section>

              <section className="admin-events-card">
                <div className="section-heading"><h2>Manage events</h2><span className="result-count">{adminList.length} of {events.length}</span></div>
                <div className="admin-tools">
                  <label className="search-input-wrap compact"><span className="icon-s">⌕</span>
                    <input value={adminSearch} onChange={(e) => setAdminSearch(e.target.value)} placeholder="Search by name, venue or code" />
                  </label>
                  <div className="chip-row nomargin">
                    {[["all", "All"], ["upcoming", "Upcoming"], ["past", "Past"], ["low", "Low seats"]].map(([k, l]) => (
                      <button key={k} className={adminFilter === k ? "chip on" : "chip"} onClick={() => setAdminFilter(k)}>{l}</button>
                    ))}
                  </div>
                </div>
                {adminList.length === 0 ? <div className="admin-empty">{events.length === 0 ? "No events yet. Create your first one." : "No events match this filter."}</div> : (
                  <div className="admin-event-list">
                    {adminList.map((event) => {
                      const sold = Number(event.total_seats) - Number(event.available_seats);
                      const pct = Math.round((sold / Math.max(1, Number(event.total_seats))) * 100);
                      const st = getStatus(event);
                      return (
                        <article className={editingEventId === event.id ? "admin-event-row is-editing" : "admin-event-row"} key={event.id}>
                          <div className="admin-event-info">
                            <div className="admin-top"><span className="admin-event-code">{event.code}</span><span className={`mini-status status-${st.tone}`}>{st.label}</span></div>
                            <h3>{event.name}</h3>
                            <p>{event.venue} · {formatDate(event.event_date, event.event_time)}</p>
                            <div className="seat-meter small"><span style={{ width: `${pct}%` }} className={pct > 85 ? "hot" : ""} /></div>
                            <div className="admin-seat-summary">{sold} booked · {event.available_seats} left of {event.total_seats} · {money(sold * Number(event.ticket_price))} revenue</div>
                          </div>
                          <div className="admin-event-actions">
                            <button className="btn btn-outline btn-small" onClick={() => editEvent(event)}>Edit</button>
                            <button className="btn btn-danger-outline btn-small" onClick={() => setConfirm({ type: "delete", id: event.id, title: "Delete this event?", body: "Events that already have bookings can't be deleted.", action: "Delete event" })}>Delete</button>
                            <div className="qchips">{[10, 50, 100].map((n) => <button key={n} className="qchip" onClick={() => addSeats(event.id, n)}>+{n}</button>)}</div>
                            <div className="add-seats-control">
                              <input type="number" min="1" placeholder="+ Seats" value={seatInputs[event.id] || ""} onChange={(e) => setSeatInputs({ ...seatInputs, [event.id]: e.target.value })} onKeyDown={(e) => e.key === "Enter" && addSeats(event.id)} />
                              <button className="btn btn-primary btn-small" onClick={() => addSeats(event.id)}>Add</button>
                            </div>
                          </div>
                        </article>
                      );
                    })}
                  </div>
                )}
              </section>
            </div>
          </>
        )}
      </main>

      <footer className="app-footer">
        <div className="brand-logo"><span className="logo-mark">E</span> Evently</div>
        <span>© {new Date().getFullYear()} Evently</span>
      </footer>

      {selected && (() => {
        const left = Number(selected.available_seats);
        const maxQty = Math.min(left, 10);
        const p = dateParts(selected);
        const ref = booking.result?.id ? `EVT-${String(booking.result.id).padStart(5, "0")}` : null;
        const art = `art-${Number(selected.id) % 5}`;
        return (
          <Modal onClose={() => booking.state !== "loading" && setSelected(null)} label="Book tickets">
            {booking.state === "done" ? (
              <div className="success-pane">
                <div className="confetti" aria-hidden="true">
                  {CONFETTI.map((c, i) => <i key={i} style={{ "--x": `${c.x}%`, "--d": `${c.d}s`, "--c": c.c, "--r": `${c.r}deg` }} />)}
                </div>
                <div className="check-ring"><svg viewBox="0 0 24 24"><path d="M5 12.5l4.5 4.5L19 7.5" /></svg></div>
                <h3>Booking confirmed!</h3>
                <p>Your {qty} seat{qty > 1 ? "s are" : " is"} locked in. See you there.</p>
                <div className="ticket">
                  <div className={`ticket-top ${art}`}>
                    <span>{selected.category || "Event"}</span>
                    <h4>{selected.name}</h4>
                  </div>
                  <div className="ticket-grid">
                    <div><small>Date</small><b>{p.day} {p.month}</b></div>
                    <div><small>Time</small><b>{p.time}</b></div>
                    <div><small>Tickets</small><b>{qty}</b></div>
                    <div className="span2"><small>Venue</small><b>{selected.venue}</b></div>
                    <div><small>Total paid</small><b>{money(total)}</b></div>
                  </div>
                  <div className="ticket-cut"><i /><i /></div>
                  <div className="ticket-foot">
                    <span className="barcode" aria-hidden="true" />
                    {ref && (
                      <button className="ref-btn" onClick={() => { navigator.clipboard?.writeText(ref); toast("Booking reference copied."); }}>
                        <small>Booking ref</small><b>{ref}</b>
                      </button>
                    )}
                  </div>
                </div>
                <div className="success-actions">
                  <button className="btn btn-primary" onClick={() => { setSelected(null); setActiveTab("bookings"); }}>View my bookings</button>
                  <button className="btn btn-outline" onClick={() => addToCalendar(selected)}>Add to calendar</button>
                </div>
                <button className="link-btn" onClick={() => setSelected(null)}>Keep exploring</button>
              </div>
            ) : (
              <>
                <div className={`modal-hero ${art}`}>
                  <span className="date-block"><b>{p.day}</b>{p.month}</span>
                  <div><small>{selected.category || "Event"}</small><h3>{selected.name}</h3></div>
                </div>
                <p className="modal-sub tight">{selected.venue} · {p.time} · {timeLeft(selected)}</p>

                {booking.error && <div className="inline-alert" role="alert">{booking.error}</div>}

                <div className="qty-row">
                  <div><b>How many tickets?</b><small>{left} seats left · max 10 per booking</small></div>
                  <div className="stepper">
                    <button onClick={() => setQty((q) => Math.max(1, q - 1))} disabled={qty <= 1 || booking.state === "loading"} aria-label="Fewer tickets">−</button>
                    <span>{qty}</span>
                    <button onClick={() => setQty((q) => Math.min(maxQty, q + 1))} disabled={qty >= maxQty || booking.state === "loading"} aria-label="More tickets">+</button>
                  </div>
                </div>

                <div className="receipt">
                  <div><span>{money(selected.ticket_price)} × {qty} ticket{qty > 1 ? "s" : ""}</span><b>{money(total)}</b></div>
                  <div><span>Seats left after booking</span><b>{left - qty}</b></div>
                  <div className="grand"><span>Total</span><b>{money(total)}</b></div>
                </div>
                <p className="fine">Free cancellation anytime before the event starts, from My bookings.</p>

                <button className="btn btn-primary btn-full" onClick={confirmBooking} disabled={booking.state === "loading"}>
                  {booking.state === "loading" ? <><span className="btn-spin" /> Reserving your seats…</> : `Confirm booking · ${money(total)}`}
                </button>
              </>
            )}
          </Modal>
        );
      })()}

      {ticketView && (() => {
        const b = ticketView.booking;
        const ev = ticketView.event;
        const p = ev.event_date ? dateParts(ev) : null;
        const ref = `EVT-${String(b.id).padStart(5, "0")}`;

        return (
          <Modal
            onClose={() => setTicketView(null)}
            label="Digital event ticket"
          >
            <div className="digital-ticket">
              <div className="digital-ticket-head">
                <span className="ticket-brand">
                  <span className="logo-mark">E</span> Evently
                </span>

                <span className={`booking-status ${ticketView.kind === "cancelled"
                    ? "booking-cancelled"
                    : ticketView.kind === "past"
                      ? "booking-past"
                      : "booking-confirmed"
                  }`}>
                  {ticketView.kind === "cancelled"
                    ? "Cancelled"
                    : ticketView.kind === "past"
                      ? "Event ended"
                      : "Confirmed"}
                </span>
              </div>

              <div className="digital-ticket-art">
                <span>{ev.category || "EVENT"}</span>
                <h2>{ev.name || `Event #${b.event_id}`}</h2>
                <p>{ev.venue || "Venue to be announced"}</p>
              </div>

              <div className="digital-ticket-details">
                <div>
                  <small>Date</small>
                  <b>{p ? `${p.day} ${p.month}` : "Not available"}</b>
                </div>

                <div>
                  <small>Time</small>
                  <b>{p ? p.time : "Not available"}</b>
                </div>

                <div>
                  <small>Tickets</small>
                  <b>{b.tickets}</b>
                </div>

                <div>
                  <small>Total paid</small>
                  <b>{money(b.total_amount)}</b>
                </div>
              </div>

              <div className="digital-ticket-reference">
                <div>
                  <small>Booking reference</small>
                  <b>{ref}</b>
                </div>

                <div className="ticket-barcode" aria-label={`Ticket reference ${ref}`}>
                  {Array.from({ length: 38 }, (_, i) => (
                    <i
                      key={i}
                      style={{
                        width: `${i % 4 === 0 ? 3 : i % 3 === 0 ? 2 : 1}px`,
                        height: `${24 + ((i * 7) % 16)}px`,
                      }}
                    />
                  ))}
                </div>
              </div>

              <p className="digital-ticket-note">
                Keep this booking reference for your event reservation.
                This ticket view is a booking confirmation, not a venue check-in QR.
              </p>

              <div className="form-actions">
                <button
                  className="btn btn-outline"
                  onClick={() => {
                    navigator.clipboard?.writeText(ref);
                    toast("Booking reference copied.");
                  }}
                >
                  Copy reference
                </button>

                <button
                  className="btn btn-primary"
                  onClick={() => setTicketView(null)}
                >
                  Done
                </button>
              </div>
            </div>
          </Modal>
        );
      })()}

      {confirm && (
        <Modal onClose={() => !busy && setConfirm(null)} label={confirm.title}>
          <h3 className="modal-title">{confirm.title}</h3>
          <p className="modal-sub">{confirm.body}</p>
          <div className="form-actions end">
            <button className="btn btn-outline" onClick={() => setConfirm(null)} disabled={busy}>Keep it</button>
            <button className="btn btn-danger" onClick={runConfirm} disabled={busy}>{busy ? <span className="btn-spin" /> : confirm.action}</button>
          </div>
        </Modal>
      )}

      <ToastStack toasts={toasts} />
    </div>
  );
}

function ToastStack({ toasts }) {
  return (
    <div className="toast-stack" aria-live="polite">
      {toasts.map((t) => (
        <div key={t.id} className={`toast toast-${t.type}`}>
          <span className="toast-dot">{t.type === "error" ? "!" : "✓"}</span>{t.message}
        </div>
      ))}
    </div>
  );
}

export default App;
