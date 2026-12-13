export const API_BASE = (import.meta.env.VITE_API_URL || '/api').replace(/\/+$/, '');

let unauthorizedHandler: (() => void) | null = null;
let authToken: string | null = null;

export function setOnUnauthorized(handler: (() => void) | null): void {
  unauthorizedHandler = handler;
}

export function setAuthToken(token: string | null): void {
  authToken = token;
}

export function getAuthToken(): string | null {
  return authToken;
}

function resolveApiUrl(endpoint: string): string {
  const cleanEndpoint = endpoint.startsWith('/') ? endpoint : `/${endpoint}`;
  if (API_BASE.endsWith('/api') && cleanEndpoint.startsWith('/api/')) {
    return `${API_BASE}${cleanEndpoint.slice(4)}`;
  }
  return `${API_BASE}${cleanEndpoint}`;
}

export async function apiRequest<T>(endpoint: string, options: RequestInit = {}, retries = 3): Promise<T> {
  const url = resolveApiUrl(endpoint);
  const method = String(options.method || 'GET').toUpperCase();
  const effectiveRetries = method === 'GET' || method === 'HEAD' ? retries : 0;
  const isFormData = typeof FormData !== 'undefined' && options.body instanceof FormData;
  const defaultHeaders: Record<string, string> = isFormData ? {} : { 'Content-Type': 'application/json' };
  for (let attempt = 0; attempt <= effectiveRetries; attempt++) {
    try {
      const res = await fetch(url, {
        credentials: 'include',
        ...options,
        headers: {
          ...defaultHeaders,
          ...(authToken ? { Authorization: `Bearer ${authToken}` } : {}),
          ...(options.headers || {}),
        },
      });
      if (!res.ok) {
        if (res.status === 401 && unauthorizedHandler) {
          try { unauthorizedHandler(); } catch {}
        }
        let errDetail = `API error: ${res.status} ${res.statusText}`;
        let parsedDetail: unknown = undefined;
        try {
          const body = await res.json();
          if (body?.detail !== undefined) {
            parsedDetail = body.detail;
            errDetail = typeof body.detail === 'string' ? body.detail : JSON.stringify(body.detail);
          }
        } catch {}
        const err = new Error(errDetail) as Error & { status?: number; detail?: unknown };
        err.status = res.status;
        err.detail = parsedDetail;
        throw err;
      }
      if (res.status === 204 || res.status === 205 || res.headers.get('content-length') === '0') {
        return undefined as T;
      }
      const rawText = await res.text();
      return (rawText ? JSON.parse(rawText) : undefined) as T;
    } catch (err: any) {
      const status: number | undefined = typeof err?.status === 'number' ? err.status : undefined;
      const isTransientGateway = status === 502 || status === 503 || status === 504;
      const isNetworkError = status === undefined && (err?.name === 'TypeError' || err?.message?.includes('Failed to fetch') || err?.message?.includes('NetworkError'));
      if (attempt < effectiveRetries && (isTransientGateway || isNetworkError)) {
        await new Promise((r) => setTimeout(r, 1500 * (attempt + 1)));
        continue;
      }
      throw err;
    }
  }
  throw new Error(`Failed to fetch ${url} after ${effectiveRetries} retries`);
}
