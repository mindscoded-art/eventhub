import { useState } from "react";
import { Ticket, Lock, Mail, User, Sparkles, ArrowRight } from "lucide-react";

export function AuthView({ onLogin, onRegister, onClearError, loading, error }) {
  const [mode, setMode] = useState("login");
  const [fullName, setFullName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [successMsg, setSuccessMsg] = useState("");

  const switchMode = (nextMode) => {
    setMode(nextMode);
    setSuccessMsg("");
    onClearError?.();
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (loading) return;
    setSuccessMsg("");
    if (mode === "login") {
      await onLogin({ email, password });
    } else {
      const ok = await onRegister({ full_name: fullName, email, password });
      if (ok) {
        setSuccessMsg("Account created! Signing you in...");
        await onLogin({ email, password });
      }
    }
  };

  const fillDemo = (demoEmail, demoPass) => {
    switchMode("login");
    setEmail(demoEmail);
    setPassword(demoPass);
  };

  return (
    <div className="min-h-screen relative overflow-hidden flex items-center justify-center px-4 py-10 sm:py-12">
      <div className="absolute inset-0 bg-[radial-gradient(circle_at_top_left,_rgba(99,102,241,0.22),_transparent_45%),radial-gradient(circle_at_bottom_right,_rgba(16,185,129,0.18),_transparent_40%)] pointer-events-none" />

      <div className="relative z-10 w-full max-w-5xl grid lg:grid-cols-2 gap-8 items-center">
        {/* Left Hero Pitch */}
        <div className="space-y-6 text-left min-w-0">
          <div className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full bg-indigo-500/10 border border-indigo-400/25 text-indigo-300 text-xs font-semibold tracking-wide uppercase">
            <Sparkles className="w-3.5 h-3.5" />
            EventHub Ticketing Platform
          </div>
          <h1 className="text-3xl sm:text-5xl font-extrabold tracking-tight text-white leading-tight">
            Reserve unforgettable{" "}
            <span className="bg-gradient-to-r from-indigo-400 via-violet-400 to-emerald-400 bg-clip-text text-transparent">
              live experiences
            </span>{" "}
            in seconds.
          </h1>
          <p className="text-slate-400 text-base sm:text-lg leading-relaxed max-w-lg">
            Browse upcoming concerts, conferences, sports finals, and theatre shows with live seat inventory, instant booking confirmations, and hassle-free cancellations.
          </p>

          <div className="glass-panel rounded-2xl p-4 space-y-3 max-w-md">
            <p className="text-xs font-semibold uppercase tracking-wider text-slate-400">
              Quick Demo Credentials (requires SEED_DEMO_DATA=true)
            </p>
            <div className="flex flex-wrap gap-2">
              <button
                type="button"
                onClick={() => fillDemo("suyash@eventhub.com", "User@123")}
                className="px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-xs font-medium text-slate-200 border border-slate-700 transition cursor-pointer"
              >
                Fill User (suyash@eventhub.com)
              </button>
              <button
                type="button"
                onClick={() => fillDemo("admin@eventhub.com", "Admin@123")}
                className="px-3 py-1.5 rounded-lg bg-indigo-500/20 hover:bg-indigo-500/30 text-xs font-medium text-indigo-200 border border-indigo-400/30 transition cursor-pointer"
              >
                Fill Admin (admin@eventhub.com)
              </button>
            </div>
          </div>
        </div>

        {/* Right Auth Card */}
        <div className="glass-panel rounded-3xl p-6 sm:p-9 shadow-2xl min-w-0">
          <div className="flex items-center justify-between mb-6">
            <div className="flex items-center gap-2.5">
              <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-indigo-500 to-violet-600 flex items-center justify-center shadow-lg shadow-indigo-500/25 shrink-0">
                <Ticket className="w-5 h-5 text-white" />
              </div>
              <div>
                <h2 className="text-xl font-bold text-white">
                  {mode === "login" ? "Welcome back" : "Create account"}
                </h2>
                <p className="text-xs text-slate-400">
                  {mode === "login"
                    ? "Sign in to manage events & bookings"
                    : "Register to book your next event"}
                </p>
              </div>
            </div>
          </div>

          <div className="grid grid-cols-2 gap-1 p-1 bg-slate-900/90 rounded-xl mb-6 border border-slate-800">
            <button
              type="button"
              onClick={() => switchMode("login")}
              className={`py-2 rounded-lg text-sm font-semibold transition cursor-pointer ${
                mode === "login"
                  ? "bg-indigo-600 text-white shadow"
                  : "text-slate-400 hover:text-white"
              }`}
            >
              Sign In
            </button>
            <button
              type="button"
              onClick={() => switchMode("register")}
              className={`py-2 rounded-lg text-sm font-semibold transition cursor-pointer ${
                mode === "register"
                  ? "bg-indigo-600 text-white shadow"
                  : "text-slate-400 hover:text-white"
              }`}
            >
              Register
            </button>
          </div>

          {error && (
            <div
              role="alert"
              className="mb-4 rounded-xl bg-rose-500/15 border border-rose-500/30 px-4 py-3 text-sm text-rose-200"
            >
              {error}
            </div>
          )}
          {successMsg && (
            <div
              role="status"
              className="mb-4 rounded-xl bg-emerald-500/15 border border-emerald-500/30 px-4 py-3 text-sm text-emerald-200"
            >
              {successMsg}
            </div>
          )}

          <form onSubmit={handleSubmit} className="space-y-4">
            {mode === "register" && (
              <div>
                <label htmlFor="auth-full-name" className="block text-xs font-medium text-slate-300 mb-1.5">
                  Full Name
                </label>
                <div className="relative">
                  <User className="w-4 h-4 text-slate-400 absolute left-3.5 top-3.5" />
                  <input
                    id="auth-full-name"
                    type="text"
                    required
                    minLength={2}
                    value={fullName}
                    onChange={(e) => setFullName(e.target.value)}
                    placeholder="Suyash Dwivedi"
                    className="w-full pl-10 pr-4 py-2.5 rounded-xl bg-slate-900/90 border border-slate-700/80 text-white placeholder:text-slate-500 focus:outline-none focus:ring-2 focus:ring-indigo-500"
                  />
                </div>
              </div>
            )}

            <div>
              <label htmlFor="auth-email" className="block text-xs font-medium text-slate-300 mb-1.5">
                Email Address
              </label>
              <div className="relative">
                <Mail className="w-4 h-4 text-slate-400 absolute left-3.5 top-3.5" />
                <input
                  id="auth-email"
                  type="email"
                  required
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  placeholder="you@example.com"
                  className="w-full pl-10 pr-4 py-2.5 rounded-xl bg-slate-900/90 border border-slate-700/80 text-white placeholder:text-slate-500 focus:outline-none focus:ring-2 focus:ring-indigo-500"
                />
              </div>
            </div>

            <div>
              <label htmlFor="auth-password" className="block text-xs font-medium text-slate-300 mb-1.5">
                Password
              </label>
              <div className="relative">
                <Lock className="w-4 h-4 text-slate-400 absolute left-3.5 top-3.5" />
                <input
                  id="auth-password"
                  type="password"
                  required
                  minLength={6}
                  maxLength={72}
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder="••••••••"
                  className="w-full pl-10 pr-4 py-2.5 rounded-xl bg-slate-900/90 border border-slate-700/80 text-white placeholder:text-slate-500 focus:outline-none focus:ring-2 focus:ring-indigo-500"
                />
              </div>
            </div>

            <button
              type="submit"
              disabled={loading}
              className="w-full py-3 rounded-xl bg-gradient-to-r from-indigo-600 to-violet-600 hover:from-indigo-500 hover:to-violet-500 text-white font-semibold text-sm shadow-lg shadow-indigo-500/25 flex items-center justify-center gap-2 transition disabled:opacity-60 disabled:cursor-not-allowed cursor-pointer"
            >
              {loading
                ? "Please wait..."
                : mode === "login"
                ? "Sign In to EventHub"
                : "Create Free Account"}
              <ArrowRight className="w-4 h-4" />
            </button>
          </form>
        </div>
      </div>
    </div>
  );
}
