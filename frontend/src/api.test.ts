import { afterEach, describe, expect, it, vi } from "vitest";
import { api, getApiBase, setApiBase } from "./api";

const storage = new Map<string, string>();
const localStorageMock = {
  getItem: (key: string) => storage.get(key) ?? null,
  setItem: (key: string, value: string) => { storage.set(key, value); },
  removeItem: (key: string) => { storage.delete(key); },
  clear: () => storage.clear(),
};

describe("frontend API client", () => {
  afterEach(() => { vi.restoreAllMocks(); vi.unstubAllGlobals(); storage.clear(); });
  it("normalizes and persists the backend URL", () => {
    vi.stubGlobal("localStorage", localStorageMock);
    setApiBase("http://localhost:8000///");
    expect(getApiBase()).toBe("http://localhost:8000");
  });
  it("loads backend health", async () => {
    vi.stubGlobal("localStorage", localStorageMock);
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue({
      ok: true, json: async () => ({ status: "ok", service: "Living AI" }),
    }));
    await expect(api.health()).resolves.toEqual({ status: "ok", service: "Living AI" });
  });
  it("surfaces backend error details", async () => {
    vi.stubGlobal("localStorage", localStorageMock);
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue({
      ok: false, status: 502, json: async () => ({ detail: "Model unavailable" }),
    }));
    await expect(api.health()).rejects.toThrow("Model unavailable");
  });
});
