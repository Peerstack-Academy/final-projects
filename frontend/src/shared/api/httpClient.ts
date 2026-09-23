const BASE = '/api/v1';

function token(): string | null {
  return localStorage.getItem('auctionhub_token');
}

interface RequestOptions {
  method?: string;
  body?: unknown;
  currency?: string;
}

async function request<T>(path: string, opts: RequestOptions = {}): Promise<T> {
  const headers: Record<string, string> = {
    'Content-Type': 'application/json',
  };

  const tok = token();
  if (tok) headers['Authorization'] = `Bearer ${tok}`;
  if (opts.currency) headers['X-Currency'] = opts.currency;

  const res = await fetch(`${BASE}${path}`, {
    method: opts.method ?? 'GET',
    headers,
    body: opts.body !== undefined ? JSON.stringify(opts.body) : undefined,
  });

  if (!res.ok) {
    const error = await res.json().catch(() => ({ message: res.statusText }));
    const err = Object.assign(new Error(error.message ?? 'Request failed'), {
      status: res.status,
      body: error,
    });
    throw err;
  }

  if (res.status === 204) return undefined as T;
  return res.json() as Promise<T>;
}

export const http = {
  get: <T>(path: string, opts?: Pick<RequestOptions, 'currency'>) =>
    request<T>(path, { ...opts }),
  post: <T>(path: string, body: unknown, opts?: Pick<RequestOptions, 'currency'>) =>
    request<T>(path, { method: 'POST', body, ...opts }),
  patch: <T>(path: string, body: unknown) =>
    request<T>(path, { method: 'PATCH', body }),
};
