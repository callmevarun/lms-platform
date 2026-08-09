// A thin wrapper around fetch() that automatically attaches the stored
// access token as an Authorization header. Every component that needs
// to call a protected endpoint uses THIS instead of raw fetch() --
// meaning if the token-attaching logic ever needs to change (e.g. to
// auto-refresh an expired token later), there's exactly one place to
// change it, not one place per component.
export function authFetch(url: string, options: RequestInit = {}): Promise<Response> {
  const token = localStorage.getItem("access");

  return fetch(url, {
    ...options, // keep anything the caller already specified (method, body, etc.)
    headers: {
      ...options.headers, // keep any headers the caller already specified
      Authorization: token ? `Bearer ${token}` : "",
      "Content-Type": "application/json",
    },
  });
}