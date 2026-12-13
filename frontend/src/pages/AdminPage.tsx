import { useEffect, useState, FormEvent } from "react";
import toast from "react-hot-toast";
import { eventsApi, type Event, type CreateEventPayload } from "../api";
import { PageSpinner } from "../components/Spinner";
import { ErrorMessage } from "../components/ErrorMessage";

const CATEGORIES = ["concert", "conference", "sports", "theatre"];

const EMPTY: CreateEventPayload = {
  event_code: "", name: "", venue: "",
  category: "concert", date_time: "",
  ticket_price: 0, seats_available: 0,
};

export function AdminPage() {
  const [events, setEvents] = useState<Event[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [form, setForm] = useState<CreateEventPayload>(EMPTY);
  const [editId, setEditId] = useState<string | null>(null);
  const [saving, setSaving] = useState(false);
  const [addSeatsId, setAddSeatsId] = useState<string | null>(null);
  const [seatCount, setSeatCount] = useState(1);

  useEffect(() => { loadEvents(); }, []);

  async function loadEvents() {
    setLoading(true);
    try {
      const { data } = await eventsApi.list();
      setEvents(data);
    } catch { setError("Failed to load events."); }
    finally { setLoading(false); }
  }

  function startEdit(event: Event) {
    setEditId(event.id);
    setForm({
      event_code: event.event_code,
      name: event.name,
      venue: event.venue,
      category: event.category,
      date_time: event.date_time.slice(0, 16),
      ticket_price: Number(event.ticket_price),
      seats_available: event.seats_available,
    });
  }

  function cancelEdit() { setEditId(null); setForm(EMPTY); }

  async function handleSave(e: FormEvent) {
    e.preventDefault();
    setSaving(true);
    try {
      const payload = {
        ...form,
        date_time: new Date(form.date_time).toISOString(),
        ticket_price: Number(form.ticket_price),
        seats_available: Number(form.seats_available),
      };
      if (editId) {
        await eventsApi.update(editId, payload);
        toast.success("Event updated.");
      } else {
        await eventsApi.create(payload);
        toast.success("Event created.");
      }
      cancelEdit();
      loadEvents();
    } catch (err: any) {
      toast.error(err.response?.data?.detail ?? "Save failed.");
    } finally { setSaving(false); }
  }

  async function handleDelete(id: string, name: string) {
    if (!window.confirm(`Delete "${name}"? This cannot be undone.`)) return;
    try {
      await eventsApi.delete(id);
      toast.success("Event deleted.");
      setEvents((prev) => prev.filter((e) => e.id !== id));
    } catch (err: any) {
      toast.error(err.response?.data?.detail ?? "Delete failed.");
    }
  }

  async function handleAddSeats(id: string) {
    try {
      await eventsApi.addSeats(id, seatCount);
      toast.success(`Added ${seatCount} seats.`);
      setAddSeatsId(null);
      setSeatCount(1);
      loadEvents();
    } catch (err: any) {
      toast.error(err.response?.data?.detail ?? "Failed.");
    }
  }

  if (loading) return <PageSpinner />;

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Admin Panel</h1>
        <p className="text-gray-500 text-sm mt-1">Manage events, seats, and bookings.</p>
      </div>

      {error && <ErrorMessage message={error} />}

      {/* Create / Edit form */}
      <div className="card p-6">
        <h2 className="text-lg font-semibold text-gray-800 mb-4">
          {editId ? "Edit Event" : "Create New Event"}
        </h2>
        <form onSubmit={handleSave} className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div>
            <label className="block text-xs font-medium text-gray-600 mb-1">Event Code *</label>
            <input className="input" required value={form.event_code}
              onChange={(e) => setForm({ ...form, event_code: e.target.value })} />
          </div>
          <div>
            <label className="block text-xs font-medium text-gray-600 mb-1">Name *</label>
            <input className="input" required value={form.name}
              onChange={(e) => setForm({ ...form, name: e.target.value })} />
          </div>
          <div>
            <label className="block text-xs font-medium text-gray-600 mb-1">Venue *</label>
            <input className="input" required value={form.venue}
              onChange={(e) => setForm({ ...form, venue: e.target.value })} />
          </div>
          <div>
            <label className="block text-xs font-medium text-gray-600 mb-1">Category *</label>
            <select className="input" value={form.category}
              onChange={(e) => setForm({ ...form, category: e.target.value })}>
              {CATEGORIES.map((c) => <option key={c} value={c}>{c}</option>)}
            </select>
          </div>
          <div>
            <label className="block text-xs font-medium text-gray-600 mb-1">Date & Time *</label>
            <input type="datetime-local" className="input" required value={form.date_time}
              onChange={(e) => setForm({ ...form, date_time: e.target.value })} />
          </div>
          <div>
            <label className="block text-xs font-medium text-gray-600 mb-1">Ticket Price (£) *</label>
            <input type="number" className="input" required min={0} step={0.01}
              value={form.ticket_price}
              onChange={(e) => setForm({ ...form, ticket_price: Number(e.target.value) })} />
          </div>
          <div>
            <label className="block text-xs font-medium text-gray-600 mb-1">Seats Available *</label>
            <input type="number" className="input" required min={0}
              value={form.seats_available}
              onChange={(e) => setForm({ ...form, seats_available: Number(e.target.value) })} />
          </div>
          <div className="flex items-end gap-3 md:col-span-2">
            <button type="submit" className="btn-primary" disabled={saving}>
              {saving ? "Saving…" : editId ? "Update Event" : "Create Event"}
            </button>
            {editId && (
              <button type="button" className="btn-secondary" onClick={cancelEdit}>
                Cancel
              </button>
            )}
          </div>
        </form>
      </div>

      {/* Events table */}
      <div className="card overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead className="bg-gray-50 border-b border-gray-200">
              <tr>
                {["Code", "Name", "Venue", "Category", "Date", "Price", "Seats", "Actions"].map((h) => (
                  <th key={h} className="px-4 py-3 text-left text-xs font-semibold text-gray-500 uppercase tracking-wide">
                    {h}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-100">
              {events.length === 0 ? (
                <tr><td colSpan={8} className="text-center py-8 text-gray-400">No events yet.</td></tr>
              ) : events.map((ev) => (
                <tr key={ev.id} className="hover:bg-gray-50 transition-colors">
                  <td className="px-4 py-3 font-mono text-xs text-gray-600">{ev.event_code}</td>
                  <td className="px-4 py-3 font-medium text-gray-900">{ev.name}</td>
                  <td className="px-4 py-3 text-gray-600">{ev.venue}</td>
                  <td className="px-4 py-3">
                    <span className="capitalize text-xs bg-gray-100 text-gray-700 px-2 py-0.5 rounded-full">
                      {ev.category}
                    </span>
                  </td>
                  <td className="px-4 py-3 text-gray-600 text-xs">
                    {new Date(ev.date_time).toLocaleString("en-GB")}
                  </td>
                  <td className="px-4 py-3 font-semibold text-blue-600">
                    £{Number(ev.ticket_price).toFixed(2)}
                  </td>
                  <td className="px-4 py-3">
                    {addSeatsId === ev.id ? (
                      <div className="flex items-center gap-1">
                        <input type="number" className="input w-16 text-center py-0.5 text-xs"
                          min={1} value={seatCount}
                          onChange={(e) => setSeatCount(Math.max(1, parseInt(e.target.value) || 1))} />
                        <button onClick={() => handleAddSeats(ev.id)}
                          className="text-xs btn-primary py-0.5 px-2">+</button>
                        <button onClick={() => setAddSeatsId(null)}
                          className="text-xs btn-secondary py-0.5 px-2">✕</button>
                      </div>
                    ) : (
                      <div className="flex items-center gap-1">
                        <span className={`font-semibold ${ev.seats_available === 0 ? "text-red-500" : "text-green-600"}`}>
                          {ev.seats_available}
                        </span>
                        <button onClick={() => { setAddSeatsId(ev.id); setSeatCount(1); }}
                          className="text-xs text-blue-600 hover:underline ml-1">+seats</button>
                      </div>
                    )}
                  </td>
                  <td className="px-4 py-3">
                    <div className="flex gap-2">
                      <button onClick={() => startEdit(ev)}
                        className="text-xs btn-secondary py-1 px-2">Edit</button>
                      <button onClick={() => handleDelete(ev.id, ev.name)}
                        className="text-xs btn-danger py-1 px-2">Delete</button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
