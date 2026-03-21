import { supabase } from "@/lib/supabase";

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

function buildUrl(path) {
  if (path.startsWith("http://") || path.startsWith("https://")) {
    return path;
  }

  const normalizedPath = path.startsWith("/") ? path : `/${path}`;
  return `${API_BASE_URL}${normalizedPath}`;
}

async function getAccessToken() {
  const {
    data: { session },
  } = await supabase.auth.getSession();
  return session?.access_token;
}

function handleUnauthorized() {
  if (typeof window !== "undefined") {
    window.location.href = "/login";
  }
}

function getErrorMessage(payload, fallback, status) {
  if (typeof payload === "string" && payload.trim()) {
    return payload;
  }

  if (payload?.detail) {
    return typeof payload.detail === "string"
      ? payload.detail
      : JSON.stringify(payload.detail);
  }

  if (payload?.message) {
    return payload.message;
  }

  return `${fallback} (status ${status})`;
}

/**
 * Central HTTP client for Vocalyx backend requests.
 */
export async function apiRequest(method, path, body, options = {}) {
  const { allowStatuses = [] } = options;
  const token = await getAccessToken();

  const headers = {
    "Content-Type": "application/json",
    ...(token ? { Authorization: `Bearer ${token}` } : {}),
  };

  const response = await fetch(buildUrl(path), {
    method,
    headers,
    body: body !== undefined ? JSON.stringify(body) : undefined,
  });

  const contentType = response.headers.get("content-type") || "";
  const hasJson = contentType.includes("application/json");
  const payload = hasJson ? await response.json() : await response.text();

  if (response.status === 401) {
    handleUnauthorized();
  }

  if (!response.ok && !allowStatuses.includes(response.status)) {
    const error = new Error(
      getErrorMessage(payload, "Request failed", response.status)
    );
    error.status = response.status;
    error.data = payload;
    throw error;
  }

  return {
    data: payload,
    status: response.status,
    ok: response.ok,
  };
}

export async function apiGet(path, options = {}) {
  const response = await apiRequest("GET", path, undefined, options);
  return response.data;
}

export async function apiPost(path, body, options = {}) {
  const response = await apiRequest("POST", path, body, options);
  return response.data;
}

export async function apiPatch(path, body, options = {}) {
  const response = await apiRequest("PATCH", path, body, options);
  return response.data;
}
