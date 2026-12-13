import { useEffect, useState } from "react";
import toast from "react-hot-toast";
import { eventsApi, type Event, type SearchParams } from "../api";
import { EventCard } from "../components/EventCard";
import { PageSpinner } from "../components/Spinner";
import { ErrorMessage } from "../components/ErrorMessage";
import { SearchBar } from "../components/SearchBar";

export function EventsPage() {
  const [events, setEvents] = useState<Event[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [params, setParams] = useState<SearchParams>({});
  const [searching, setSearching] = useState(false);

  useEffect(() => {
    fetchEvents();
  }, []);

  async function fetchEvents() {
    setLoading(true);
    setError("");
    try {
      const { data } = await eventsApi.list();
      setEvents(data);
    } catch {
      setError("Failed to load events. Please try again.");
    } finally {
      setLoading(false);
    }
  }

  async function handleSearch(newParams: SearchParams) {
    setParams(newParams);
    setSearching(true);
    setError("");
    try {
      const { data } = await eventsApi.search(newParams);
      setEvents(data);
    } catch {
      setError("Search failed. Please try again.");
    } finally {
      setSearching(false);
    }
  }

  async function handleClearSearch() {
    setParams({});
    await fetchEvents();
  }

  function handleBookingSuccess() {
    // Refresh list so seats_available updates
    const p = Object.keys(params).length > 0 ? params : undefined;
    if (p) handleSearch(p);
    else fetchEvents();
  }

  if (loading) return <PageSpinner />;

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Upcoming Events</h1>
        <p className="text-gray-500 text-sm mt-1">Browse and book tickets for upcoming events.</p>
      </div>

      {/* Search bar */}
      <SearchBar onSearch={handleSearch} onClear={handleClearSearch} loading={searching} />

      {error && <ErrorMessage message={error} />}

      {/* Results */}
      {events.length === 0 ? (
        <div className="text-center py-16 text-gray-400">
          <span className="text-5xl">🎫</span>
          <p className="mt-3 text-lg font-medium">No events found</p>
          <p className="text-sm">Try adjusting your search filters.</p>
        </div>
      ) : (
        <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
          {events.map((event) => (
            <EventCard
              key={event.id}
              event={event}
              onBookingSuccess={handleBookingSuccess}
            />
          ))}
        </div>
      )}
    </div>
  );
}
