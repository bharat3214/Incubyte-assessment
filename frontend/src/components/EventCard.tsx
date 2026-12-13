import { useState } from "react";
import toast from "react-hot-toast";
import { eventsApi, type Event } from "../api";

const CATEGORY_EMOJI: Record<string, string> = {
  concert: "🎵", conference: "🎤", sports: "⚽", theatre: "🎭",
};
const CATEGORY_COLOR: Record<string, string> = {
  concert: "bg-purple-100 text-purple-700",
  conference: "bg-blue-100 text-blue-700",
  sports: "bg-green-100 text-green-700",
  theatre: "bg-amber-100 text-amber-700",
};

interface Props {
  event: Event;
  onBookingSuccess: () => void;
}

export function EventCard({ event, onBookingSuccess }: Props) {
  const [tickets, setTickets] = useState(1);
  const [booking, setBooking] = useState(false);
  const [showPicker, setShowPicker] = useState(false);

  const isPast = new Date(event.date_time) <= new Date();
  const isSoldOut = event.seats_available === 0;
  const disabled = isPast || isSoldOut;

  async function handleBook() {
    setBooking(true);
    try {
      await eventsApi.book(event.id, tickets);
      toast.success(`🎉 Booked ${tickets} ticket${tickets > 1 ? "s" : ""}!`);
      setShowPicker(false);
      setTickets(1);
      onBookingSuccess();
    } catch (err: any) {
      toast.error(err.response?.data?.detail ?? "Booking failed.");
    } finally {
      setBooking(false);
    }
  }

  const formattedDate = new Intl.DateTimeFormat("en-GB", {
    dateStyle: "medium", timeStyle: "short",
  }).format(new Date(event.date_time));

  return (
    <div className="card flex flex-col overflow-hidden">
      {/* Category banner */}
      <div className={`px-4 py-1.5 text-xs font-semibold uppercase tracking-wide ${CATEGORY_COLOR[event.category] ?? "bg-gray-100 text-gray-600"}`}>
        {CATEGORY_EMOJI[event.category]} {event.category}
      </div>

      <div className="p-5 flex flex-col flex-1">
        <h3 className="text-lg font-bold text-gray-900 leading-snug">{event.name}</h3>
        <p className="text-sm text-gray-500 mt-1">📍 {event.venue}</p>
        <p className="text-sm text-gray-500 mt-0.5">🗓 {formattedDate}</p>

        <div className="mt-3 flex items-center justify-between">
          <span className="text-xl font-bold text-blue-600">
            £{Number(event.ticket_price).toFixed(2)}
          </span>
          <span className={`text-xs font-medium px-2 py-1 rounded-full ${
            isSoldOut ? "bg-red-100 text-red-600" :
            event.seats_available < 10 ? "bg-amber-100 text-amber-700" :
            "bg-green-100 text-green-700"
          }`}>
            {isSoldOut ? "Sold out" : `${event.seats_available} left`}
          </span>
        </div>

        <div className="mt-4">
          {!showPicker ? (
            <button
              className="btn-primary w-full"
              onClick={() => setShowPicker(true)}
              disabled={disabled}
              title={isPast ? "Event has started" : isSoldOut ? "Sold out" : ""}
            >
              {isPast ? "Event started" : isSoldOut ? "Sold out" : "Book tickets"}
            </button>
          ) : (
            <div className="space-y-2">
              <div className="flex items-center gap-2">
                <label className="text-sm font-medium text-gray-700 w-24">Tickets</label>
                <input
                  type="number"
                  className="input w-24 text-center"
                  min={1}
                  max={event.seats_available}
                  value={tickets}
                  onChange={(e) => setTickets(Math.max(1, parseInt(e.target.value) || 1))}
                />
              </div>
              <p className="text-xs text-gray-500">
                Total: <strong>£{(Number(event.ticket_price) * tickets).toFixed(2)}</strong>
              </p>
              <div className="flex gap-2">
                <button className="btn-primary flex-1" onClick={handleBook} disabled={booking}>
                  {booking ? "Booking…" : "Confirm"}
                </button>
                <button className="btn-secondary flex-1" onClick={() => setShowPicker(false)}>
                  Cancel
                </button>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
