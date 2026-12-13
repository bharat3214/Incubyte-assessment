/**
 * EventCard.test.tsx — Tests for the EventCard component.
 *
 * Covers: disabled state (sold out / past), ticket picker rendering,
 * booking API call on confirm.
 */

import { render, screen, fireEvent, waitFor } from "@testing-library/react";
import { vi, describe, it, expect, beforeEach } from "vitest";
import { EventCard } from "../src/components/EventCard";
import * as api from "../src/api";
import type { Event } from "../src/api";

vi.mock("../src/api", async () => {
  const actual = await vi.importActual<typeof api>("../src/api");
  return {
    ...actual,
    eventsApi: { ...actual.eventsApi, book: vi.fn() },
  };
});

function makeEvent(overrides: Partial<Event> = {}): Event {
  return {
    id: "evt-1",
    event_code: "EVT-001",
    name: "Test Concert",
    venue: "Test Arena",
    category: "concert",
    date_time: new Date(Date.now() + 86400000 * 10).toISOString(), // 10 days future
    ticket_price: "50.00",
    seats_available: 100,
    created_at: new Date().toISOString(),
    ...overrides,
  };
}

describe("EventCard", () => {
  beforeEach(() => vi.clearAllMocks());

  it("renders event name, venue, price", () => {
    render(<EventCard event={makeEvent()} onBookingSuccess={() => {}} />);
    expect(screen.getByText("Test Concert")).toBeInTheDocument();
    expect(screen.getByText(/Test Arena/i)).toBeInTheDocument();
    expect(screen.getByText(/£50\.00/)).toBeInTheDocument();
  });

  it("shows 'Book tickets' button for a future, available event", () => {
    render(<EventCard event={makeEvent()} onBookingSuccess={() => {}} />);
    expect(screen.getByRole("button", { name: /book tickets/i })).toBeEnabled();
  });

  it("disables booking for a sold-out event", () => {
    render(
      <EventCard event={makeEvent({ seats_available: 0 })} onBookingSuccess={() => {}} />
    );
    expect(screen.getByRole("button", { name: /sold out/i })).toBeDisabled();
  });

  it("disables booking for a past event", () => {
    const pastDate = new Date(Date.now() - 86400000).toISOString();
    render(
      <EventCard event={makeEvent({ date_time: pastDate })} onBookingSuccess={() => {}} />
    );
    expect(screen.getByRole("button", { name: /event started/i })).toBeDisabled();
  });

  it("shows ticket picker when 'Book tickets' is clicked", () => {
    render(<EventCard event={makeEvent()} onBookingSuccess={() => {}} />);
    fireEvent.click(screen.getByRole("button", { name: /book tickets/i }));
    expect(screen.getByLabelText(/tickets/i)).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /confirm/i })).toBeInTheDocument();
  });

  it("calls eventsApi.book with correct event id and ticket count on confirm", async () => {
    const bookMock = vi.mocked(api.eventsApi.book).mockResolvedValue({} as any);
    const onSuccess = vi.fn();
    render(<EventCard event={makeEvent()} onBookingSuccess={onSuccess} />);

    fireEvent.click(screen.getByRole("button", { name: /book tickets/i }));
    const input = screen.getByLabelText(/tickets/i);
    fireEvent.change(input, { target: { value: "3" } });
    fireEvent.click(screen.getByRole("button", { name: /confirm/i }));

    await waitFor(() => {
      expect(bookMock).toHaveBeenCalledWith("evt-1", 3);
      expect(onSuccess).toHaveBeenCalled();
    });
  });

  it("shows total price in the ticket picker", () => {
    render(<EventCard event={makeEvent({ ticket_price: "25.00" })} onBookingSuccess={() => {}} />);
    fireEvent.click(screen.getByRole("button", { name: /book tickets/i }));
    expect(screen.getByText(/£25\.00/)).toBeInTheDocument();
  });

  it("hides ticket picker when 'Cancel' is clicked", () => {
    render(<EventCard event={makeEvent()} onBookingSuccess={() => {}} />);
    fireEvent.click(screen.getByRole("button", { name: /book tickets/i }));
    fireEvent.click(screen.getByRole("button", { name: /^cancel$/i }));
    expect(screen.queryByLabelText(/tickets/i)).not.toBeInTheDocument();
  });
});
