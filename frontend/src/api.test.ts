import { afterEach, describe, expect, it, vi } from "vitest";
import { api, getApiBase, setApiBase } from "./api";

describe("frontend API client", () => {
  afterEach(() => { vi.restoreAllMocks(); localStorage.clear(); });
  it("normalizes and persists the backend URL", () => {
    setApiBase("http://localhost:8000///");
    expect(getApiBase()).toBe("http://localhost:8000");
  });
  it("loads backend health", async () => {
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue({
      ok: true, json: async () => ({ status: "ok", service: "Living AI" }),
    }));
    await expect(api.health()).resolves.toEqual({ status: "ok", service: "Living AI" });
  });
  it("surfaces backend error details", async () => {
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue({
      ok: false, status: 502, json: async () => ({ detail: "Model unavailable" }),
    }));
    await expect(api.health()).rejects.toThrow("Model unavailable");
  });
});
