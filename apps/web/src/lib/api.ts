const API_BASE = process.env.NEXT_PUBLIC_API_BASE ?? 'http://localhost:8100';
const TOKEN_KEY = 'kh-token';

export class ApiError extends Error {
  status: number;

  constructor(status: number, message: string) {
    super(message);
    this.status = status;
  }
}

export function getToken(): string | null {
  return localStorage.getItem(TOKEN_KEY);
}

export function setToken(token: string | null): void {
  if (token === null) {
    localStorage.removeItem(TOKEN_KEY);
    return;
  }
  localStorage.setItem(TOKEN_KEY, token);
}

export async function request(path: string, init: RequestInit = {}): Promise<Response> {
  const headers = new Headers(init.headers);
  const token = getToken();
  if (token !== null) {
    headers.set('Authorization', `Bearer ${token}`);
  }
  if (typeof init.body === 'string') {
    headers.set('Content-Type', 'application/json');
  }
  const response = await fetch(`${API_BASE}/api${path}`, { ...init, headers });
  if (response.ok) {
    return response;
  }
  if (response.status === 401 && token !== null) {
    setToken(null);
    window.location.assign('/login');
  }
  const body = await response.json().catch(() => null);
  throw new ApiError(response.status, body?.detail ?? 'Có lỗi xảy ra, vui lòng thử lại');
}

export async function apiGet<T>(path: string): Promise<T> {
  const response = await request(path);
  return response.json();
}

export async function apiSend<T>(method: string, path: string, body?: unknown): Promise<T> {
  let payload: BodyInit | undefined;
  if (body instanceof FormData) {
    payload = body;
  } else if (body !== undefined) {
    payload = JSON.stringify(body);
  }
  const response = await request(path, { method, body: payload });
  if (response.status === 204) {
    return undefined as T;
  }
  return response.json();
}

export async function downloadFile(path: string, filename: string): Promise<void> {
  const response = await request(path);
  const url = URL.createObjectURL(await response.blob());
  const link = document.createElement('a');
  link.href = url;
  link.download = filename;
  link.click();
  URL.revokeObjectURL(url);
}

export function toQuery(params: Record<string, string | number | undefined>): string {
  const query = new URLSearchParams();
  for (const [key, value] of Object.entries(params)) {
    if (value !== undefined && value !== '') {
      query.set(key, String(value));
    }
  }
  const text = query.toString();
  return text === '' ? '' : `?${text}`;
}
