import { Search, SlidersHorizontal, RotateCcw } from "lucide-react";

const CATEGORIES = ["", "concert", "conference", "sports", "theatre"];

export function SearchFilterBar({
  filters,
  onChange,
  onSearch,
  onReset,
  loading,
}) {
  const handleField = (key, value) => {
    onChange({ ...filters, [key]: value });
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    onSearch();
  };

  return (
    <form
      onSubmit={handleSubmit}
      className="glass-panel rounded-2xl p-4 sm:p-5 space-y-4"
    >
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="flex items-center gap-2 text-sm font-semibold text-slate-200">
          <SlidersHorizontal className="w-4 h-4 text-indigo-400" />
          Search & Filter Upcoming Events
        </div>
        <button
          type="button"
          onClick={onReset}
          className="inline-flex items-center gap-1.5 text-xs font-medium text-slate-400 hover:text-white transition cursor-pointer"
        >
          <RotateCcw className="w-3.5 h-3.5" />
          Reset Filters
        </button>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
        <div className="relative">
          <Search className="w-4 h-4 text-slate-400 absolute left-3 top-3" />
          <input
            type="text"
            value={filters.name}
            onChange={(e) => handleField("name", e.target.value)}
            placeholder="Event name..."
            aria-label="Search by event name"
            className="w-full pl-9 pr-3 py-2 rounded-xl bg-slate-900/90 border border-slate-700/80 text-sm text-white placeholder:text-slate-500 focus:outline-none focus:ring-2 focus:ring-indigo-500"
          />
        </div>

        <input
          type="text"
          value={filters.venue}
          onChange={(e) => handleField("venue", e.target.value)}
          placeholder="Venue or city..."
          aria-label="Filter by venue"
          className="w-full px-3 py-2 rounded-xl bg-slate-900/90 border border-slate-700/80 text-sm text-white placeholder:text-slate-500 focus:outline-none focus:ring-2 focus:ring-indigo-500"
        />

        <select
          value={filters.category}
          onChange={(e) => handleField("category", e.target.value)}
          aria-label="Filter by category"
          className="w-full px-3 py-2 rounded-xl bg-slate-900/90 border border-slate-700/80 text-sm text-white focus:outline-none focus:ring-2 focus:ring-indigo-500"
        >
          {CATEGORIES.map((cat) => (
            <option key={cat || "all"} value={cat}>
              {cat ? cat.charAt(0).toUpperCase() + cat.slice(1) : "All Categories"}
            </option>
          ))}
        </select>

        <div className="grid grid-cols-2 gap-2">
          <input
            type="number"
            min="0"
            value={filters.min_price}
            onChange={(e) => handleField("min_price", e.target.value)}
            placeholder="Min ₹"
            aria-label="Minimum price"
            className="w-full px-3 py-2 rounded-xl bg-slate-900/90 border border-slate-700/80 text-sm text-white placeholder:text-slate-500 focus:outline-none focus:ring-2 focus:ring-indigo-500"
          />
          <input
            type="number"
            min="0"
            value={filters.max_price}
            onChange={(e) => handleField("max_price", e.target.value)}
            placeholder="Max ₹"
            aria-label="Maximum price"
            className="w-full px-3 py-2 rounded-xl bg-slate-900/90 border border-slate-700/80 text-sm text-white placeholder:text-slate-500 focus:outline-none focus:ring-2 focus:ring-indigo-500"
          />
        </div>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 items-end">
        <div>
          <label className="block text-[11px] font-medium text-slate-400 mb-1">
            From Date
          </label>
          <input
            type="datetime-local"
            value={filters.start_date}
            onChange={(e) => handleField("start_date", e.target.value)}
            className="w-full px-3 py-2 rounded-xl bg-slate-900/90 border border-slate-700/80 text-sm text-white focus:outline-none focus:ring-2 focus:ring-indigo-500"
          />
        </div>
        <div>
          <label className="block text-[11px] font-medium text-slate-400 mb-1">
            To Date
          </label>
          <input
            type="datetime-local"
            value={filters.end_date}
            onChange={(e) => handleField("end_date", e.target.value)}
            className="w-full px-3 py-2 rounded-xl bg-slate-900/90 border border-slate-700/80 text-sm text-white focus:outline-none focus:ring-2 focus:ring-indigo-500"
          />
        </div>
        <button
          type="submit"
          disabled={loading}
          className="w-full py-2.5 px-4 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white text-sm font-semibold transition cursor-pointer disabled:opacity-60"
        >
          {loading ? "Searching..." : "Apply Filters"}
        </button>
      </div>
    </form>
  );
}
