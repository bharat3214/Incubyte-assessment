import { useState, FormEvent } from "react";
import type { SearchParams } from "../api";

const CATEGORIES = ["", "concert", "conference", "sports", "theatre"];

interface Props {
  onSearch: (params: SearchParams) => void;
  onClear: () => void;
  loading: boolean;
}

export function SearchBar({ onSearch, onClear, loading }: Props) {
  const [name, setName] = useState("");
  const [venue, setVenue] = useState("");
  const [category, setCategory] = useState("");
  const [minPrice, setMinPrice] = useState("");
  const [maxPrice, setMaxPrice] = useState("");
  const [dateFrom, setDateFrom] = useState("");
  const [dateTo, setDateTo] = useState("");
  const [open, setOpen] = useState(false);

  function handleSubmit(e: FormEvent) {
    e.preventDefault();
    const params: SearchParams = {};
    if (name) params.name = name;
    if (venue) params.venue = venue;
    if (category) params.category = category;
    if (minPrice) params.min_price = Number(minPrice);
    if (maxPrice) params.max_price = Number(maxPrice);
    if (dateFrom) params.date_from = new Date(dateFrom).toISOString();
    if (dateTo) params.date_to = new Date(dateTo).toISOString();
    onSearch(params);
  }

  function handleClear() {
    setName(""); setVenue(""); setCategory("");
    setMinPrice(""); setMaxPrice(""); setDateFrom(""); setDateTo("");
    onClear();
  }

  return (
    <div className="card p-4">
      <form onSubmit={handleSubmit}>
        {/* Quick search row */}
        <div className="flex gap-3">
          <input
            type="text"
            className="input flex-1"
            placeholder="Search by name or keyword…"
            value={name}
            onChange={(e) => setName(e.target.value)}
          />
          <button type="submit" className="btn-primary px-6" disabled={loading}>
            {loading ? "…" : "Search"}
          </button>
          <button
            type="button"
            onClick={() => setOpen((o) => !o)}
            className="btn-secondary"
            title="Advanced filters"
          >
            ⚙ Filters
          </button>
          <button type="button" onClick={handleClear} className="btn-secondary">
            Clear
          </button>
        </div>

        {/* Advanced filters */}
        {open && (
          <div className="mt-4 grid grid-cols-2 md:grid-cols-3 gap-4">
            <div>
              <label className="block text-xs font-medium text-gray-600 mb-1">Venue</label>
              <input className="input" placeholder="Any venue" value={venue}
                onChange={(e) => setVenue(e.target.value)} />
            </div>
            <div>
              <label className="block text-xs font-medium text-gray-600 mb-1">Category</label>
              <select className="input" value={category} onChange={(e) => setCategory(e.target.value)}>
                {CATEGORIES.map((c) => (
                  <option key={c} value={c}>{c || "All categories"}</option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-xs font-medium text-gray-600 mb-1">Min price (£)</label>
              <input type="number" className="input" placeholder="0" min={0}
                value={minPrice} onChange={(e) => setMinPrice(e.target.value)} />
            </div>
            <div>
              <label className="block text-xs font-medium text-gray-600 mb-1">Max price (£)</label>
              <input type="number" className="input" placeholder="Any" min={0}
                value={maxPrice} onChange={(e) => setMaxPrice(e.target.value)} />
            </div>
            <div>
              <label className="block text-xs font-medium text-gray-600 mb-1">From date</label>
              <input type="date" className="input" value={dateFrom}
                onChange={(e) => setDateFrom(e.target.value)} />
            </div>
            <div>
              <label className="block text-xs font-medium text-gray-600 mb-1">To date</label>
              <input type="date" className="input" value={dateTo}
                onChange={(e) => setDateTo(e.target.value)} />
            </div>
          </div>
        )}
      </form>
    </div>
  );
}
