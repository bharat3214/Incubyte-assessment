import { api } from "./client";

// ── Types ────────────────────────────────────────────────────────────────────

export interface User {
  id: string;
  email: string;
  name: string;
  role: "user" | "admin";
  created_at: string;
}

export interface TokenResponse {
  access_token: string;
  token_type: string;
}

export interface Event {
  id: string;
  event_code: string;
  name: string;
  venue: string;
  category: "concert" | "conference" | "sports" | "theatre";
  date_time: string;
  ticket_price: string;
  seats_available: number;
  created_at: string;
}

export interface Booking {
  id: string;
  event_id: string;
  user_id: string;
  tickets: number;
  total_price: string;
  booked_at: string;
  status: "confirmed" | "cancelled";
}

export interface SearchParams {
  name?: string;
  venue?: string;
  category?: string;
  date_from?: string;
  date_to?: string;
  min_price?: number;
  max_price?: number;
}

export interface CreateEventPayload {
  event_code: string;
  name: string;
  venue: string;
  category: string;
  date_time: string;
  ticket_price: number;
  seats_available: number;
}

// ── Auth ─────────────────────────────────────────────────────────────────────

export const authApi = {
  register: (data: { email: string; password: string; name: string }) =>
    api.post<User>("/api/auth/register", data),

  login: (data: { email: string; password: string }) =>
    api.post<TokenResponse>("/api/auth/login", data),
};

// ── Events ───────────────────────────────────────────────────────────────────

export const eventsApi = {
  list: () => api.get<Event[]>("/api/events"),

  search: (params: SearchParams) =>
    api.get<Event[]>("/api/events/search", { params }),

  create: (data: CreateEventPayload) => api.post<Event>("/api/events", data),

  update: (id: string, data: Partial<CreateEventPayload>) =>
    api.put<Event>(`/api/events/${id}`, data),

  delete: (id: string) => api.delete(`/api/events/${id}`),

  book: (id: string, tickets: number) =>
    api.post<Booking>(`/api/events/${id}/book`, { tickets }),

  addSeats: (id: string, seats: number) =>
    api.post<Event>(`/api/events/${id}/add-seats`, { seats }),
};

// ── Bookings ─────────────────────────────────────────────────────────────────

export const bookingsApi = {
  myBookings: () => api.get<Booking[]>("/api/bookings/me"),

  cancel: (id: string) => api.post<Booking>(`/api/bookings/${id}/cancel`),
};
