/**
 * AuthContext.test.tsx — Tests for the AuthProvider / useAuth hook.
 */

import { render, screen, act } from "@testing-library/react";
import { vi, describe, it, expect, beforeEach } from "vitest";
import { AuthProvider, useAuth } from "../src/context/AuthContext";

// A minimal JWT with role='user' that expires far in the future
// Header: {"alg":"HS256","typ":"JWT"}
// Payload: {"sub":"user-1","email":"u@test.com","role":"user","exp":9999999999,"iat":1}
const FAKE_USER_TOKEN =
  "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9" +
  ".eyJzdWIiOiJ1c2VyLTEiLCJlbWFpbCI6InVAdGVzdC5jb20iLCJyb2xlIjoidXNlciIsImV4cCI6OTk5OTk5OTk5OSwiaWF0IjoxfQ" +
  ".fakeSignature";

const FAKE_ADMIN_TOKEN =
  "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9" +
  ".eyJzdWIiOiJhZG1pbi0xIiwiZW1haWwiOiJhQHRlc3QuY29tIiwicm9sZSI6ImFkbWluIiwiZXhwIjo5OTk5OTk5OTk5LCJpYXQiOjF9" +
  ".fakeSignature";

function TestConsumer() {
  const { user, isAdmin, token } = useAuth();
  return (
    <div>
      <span data-testid="role">{user?.role ?? "none"}</span>
      <span data-testid="isAdmin">{isAdmin ? "yes" : "no"}</span>
      <span data-testid="token">{token ?? "none"}</span>
    </div>
  );
}

function LoginButton({ tok }: { tok: string }) {
  const { login } = useAuth();
  return <button onClick={() => login(tok)}>Login</button>;
}

function LogoutButton() {
  const { logout } = useAuth();
  return <button onClick={logout}>Logout</button>;
}

describe("AuthContext", () => {
  beforeEach(() => {
    localStorage.clear();
    vi.clearAllMocks();
  });

  it("starts with no user when localStorage is empty", () => {
    render(<AuthProvider><TestConsumer /></AuthProvider>);
    expect(screen.getByTestId("role").textContent).toBe("none");
    expect(screen.getByTestId("token").textContent).toBe("none");
  });

  it("sets user and token after login()", async () => {
    render(
      <AuthProvider>
        <LoginButton tok={FAKE_USER_TOKEN} />
        <TestConsumer />
      </AuthProvider>
    );
    act(() => { screen.getByRole("button", { name: "Login" }).click(); });
    expect(screen.getByTestId("role").textContent).toBe("user");
    expect(screen.getByTestId("isAdmin").textContent).toBe("no");
  });

  it("sets isAdmin=true for admin token", () => {
    render(
      <AuthProvider>
        <LoginButton tok={FAKE_ADMIN_TOKEN} />
        <TestConsumer />
      </AuthProvider>
    );
    act(() => { screen.getByRole("button", { name: "Login" }).click(); });
    expect(screen.getByTestId("isAdmin").textContent).toBe("yes");
  });

  it("clears user after logout()", () => {
    localStorage.setItem("token", FAKE_USER_TOKEN);
    render(
      <AuthProvider>
        <LogoutButton />
        <TestConsumer />
      </AuthProvider>
    );
    act(() => { screen.getByRole("button", { name: "Logout" }).click(); });
    expect(screen.getByTestId("role").textContent).toBe("none");
    expect(screen.getByTestId("token").textContent).toBe("none");
  });

  it("persists token to localStorage on login", () => {
    render(
      <AuthProvider>
        <LoginButton tok={FAKE_USER_TOKEN} />
        <TestConsumer />
      </AuthProvider>
    );
    act(() => { screen.getByRole("button", { name: "Login" }).click(); });
    expect(localStorage.getItem("token")).toBe(FAKE_USER_TOKEN);
  });
});
