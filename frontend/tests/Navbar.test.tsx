/**
 * Navbar.test.tsx — Tests for Navbar guest vs authenticated rendering.
 */

import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { vi, describe, it, expect, beforeEach } from "vitest";
import { Navbar } from "../src/components/Navbar";
import { AuthProvider } from "../src/context/AuthContext";

const FAKE_USER_TOKEN =
  "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9" +
  ".eyJzdWIiOiJ1c2VyLTEiLCJlbWFpbCI6InVAdGVzdC5jb20iLCJyb2xlIjoidXNlciIsImV4cCI6OTk5OTk5OTk5OSwiaWF0IjoxfQ" +
  ".fakeSignature";

const FAKE_ADMIN_TOKEN =
  "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9" +
  ".eyJzdWIiOiJhZG1pbi0xIiwiZW1haWwiOiJhQHRlc3QuY29tIiwicm9sZSI6ImFkbWluIiwiZXhwIjo5OTk5OTk5OTk5LCJpYXQiOjF9" +
  ".fakeSignature";

vi.mock("react-router-dom", async () => {
  const actual = await vi.importActual<any>("react-router-dom");
  return { ...actual, useNavigate: () => vi.fn() };
});

function renderNav(token?: string) {
  if (token) localStorage.setItem("token", token);
  else localStorage.removeItem("token");
  return render(
    <MemoryRouter>
      <AuthProvider>
        <Navbar />
      </AuthProvider>
    </MemoryRouter>
  );
}

describe("Navbar", () => {
  beforeEach(() => localStorage.clear());

  it("shows Login and Register links when logged out", () => {
    renderNav();
    expect(screen.getByRole("link", { name: /login/i })).toBeInTheDocument();
    expect(screen.getByRole("link", { name: /register/i })).toBeInTheDocument();
  });

  it("shows Events and My Bookings links when logged in", () => {
    renderNav(FAKE_USER_TOKEN);
    expect(screen.getByRole("link", { name: /events/i })).toBeInTheDocument();
    expect(screen.getByRole("link", { name: /my bookings/i })).toBeInTheDocument();
  });

  it("does not show Admin link for regular user", () => {
    renderNav(FAKE_USER_TOKEN);
    expect(screen.queryByRole("link", { name: /admin/i })).not.toBeInTheDocument();
  });

  it("shows Admin link for admin user", () => {
    renderNav(FAKE_ADMIN_TOKEN);
    expect(screen.getByRole("link", { name: /admin/i })).toBeInTheDocument();
  });

  it("shows Logout button when logged in", () => {
    renderNav(FAKE_USER_TOKEN);
    expect(screen.getByRole("button", { name: /logout/i })).toBeInTheDocument();
  });
});
