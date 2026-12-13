import { useEffect, useState } from "react";
import toast from "react-hot-toast";
import { bookingsApi, eventsApi, type Booking, type Event } from "../api";
import { PageSpinner } from "../components/Spinner";
import { ErrorMessage } from "../components/ErrorMessage";

export function MyBookingsPage() {
  const [bookings, setBookings] = useState<Booking[]>([]);
  const [events, setEvents] = useState<Record<string, Event>>({});
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [cancelling, setCancelling] = useState<string | null>(null);

  useEffect(() => { load(); }, []);

  async function load() {
    setLoading(true);
    setError("");
    try {
      const { data } = await bookingsApi.myBookings();
      setBookings(data);
      // Fetch event details for each unique event_id
      const ids = [...new Set(data.map((b) => b.event_id))];
      const eventList = await eventsApi.list();
      const map: Record<string, Event> = {};
      eventList.data.forEach((e) => { map[e.id] = e; });
      setEvents(map);
    } catch {
      setError("Failed to load your bookings.");
    } finally {
      setLoading(false);
    }
  }

  async function handleCancel(bookingId: string) {
    setCancelling(bookingId);
    try {
      await bookingsApi.cancel(bookingId);
      toast.success("Booking cancelled. Seats returned.");
      setBookings((prev) =>
        prev.map((b) => b.id === bookingId ? { ...b, status: "cancelled" } : b)
      );
    } catch (err: any) {
      toast.error(err.response?.data?.detail ?? "Cancellation failed.");
    } finally {
      setCancelling(null);
    }
  }

  function canCancel(booking: Booking): boolean {
    if (booking.status === "cancelled") return false;
    const event = events[booking.event_id];
    if (!event) return false;
    return new Date(event.date_time) > new Date();
  }

  if (loading) return <PageSpinner />;

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">My Bookings</h1>
        <p className="text-gray-500 text-sm mt-1">All your ticket bookings in one place.</p>
      </div>

      {error && <ErrorMessage message={error} />}

      {bookings.length === 0 ? (
        <div className="text-center py-16 text-gray-400">
          <span className="text-5xl">🎫</span>
          <p className="mt-3 text-lg font-medium">No bookings yet</p>
          <p className="text-sm">Browse events and book your first tickets!</p>
        </div>
      ) : (
        <div className="space-y-4">
          {bookings.map((b) => {
            const event = events[b.event_id];
            return (
              <div key={b.id} className="card p-5 flex items-start justify-between gap-4">
                <div className="flex-1 min-w-0">
                  <p className="font-semibold text-gray-900 truncate">
                    {event?.name ?? "Unknown event"}
                  </p>
                  <p className="text-sm text-gray-500 mt-0.5">
                    {event ? new Intl.DateTimeFormat("en-GB", {
                      dateStyle: "medium", timeStyle: "short"
                    }).format(new Date(event.date_time)) : ""}
                  </p>
                  <div className="flex flex-wrap gap-3 mt-2 text-sm">
                    <span className="text-gray-600">
                      🎟 <strong>{b.tickets}</strong> ticket{b.tickets > 1 ? "s" : ""}
                    </span>
                    <span className="text-gray-600">
                      💷 <strong>£{Number(b.total_price).toFixed(2)}</strong>
                    </span>
                    <span className="text-gray-500 text-xs">
                      Booked {new Intl.DateTimeFormat("en-GB", { dateStyle: "medium" })
                        .format(new Date(b.booked_at))}
                    </span>
                  </div>
                </div>

                <div className="flex flex-col items-end gap-2 shrink-0">
                  <span className={`text-xs font-semibold px-2.5 py-1 rounded-full ${
                    b.status === "confirmed"
                      ? "bg-green-100 text-green-700"
                      : "bg-gray-100 text-gray-500 line-through"
                  }`}>
                    {b.status}
                  </span>

                  {canCancel(b) && (
                    <button
                      className="btn-danger text-xs px-3 py-1"
                      onClick={() => handleCancel(b.id)}
                      disabled={cancelling === b.id}
                    >
                      {cancelling === b.id ? "Cancelling…" : "Cancel"}
                    </button>
                  )}
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
