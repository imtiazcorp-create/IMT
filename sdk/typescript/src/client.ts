import {
  GenerateBatchRequest,
  GenerateBatchResponse,
  HighVolumeResponse,
  ReviewItem,
} from './types';

export class EduAppClient {
  constructor(private baseUrl: string, private apiKey?: string) {}

  private headers(extra?: Record<string, string>): HeadersInit {
    return {
      'Content-Type': 'application/json',
      ...(this.apiKey ? { Authorization: `Bearer ${this.apiKey}` } : {}),
      ...extra,
    };
  }

  private async request<T>(path: string, init?: RequestInit): Promise<T> {
    const res = await fetch(`${this.baseUrl}${path}`, {
      ...init,
      headers: this.headers(init?.headers as Record<string, string> | undefined),
    });
    if (!res.ok) {
      throw new Error(`Request failed: ${res.status}`);
    }
    return (await res.json()) as T;
  }

  generateBatch(body: GenerateBatchRequest) {
    return this.request<GenerateBatchResponse>('/generate/batch', {
      method: 'POST',
      body: JSON.stringify(body),
    });
  }

  highVolumeBatch(body: GenerateBatchRequest) {
    return this.request<HighVolumeResponse>('/high_volume/batch', {
      method: 'POST',
      body: JSON.stringify(body),
    });
  }

  listItems(params: Record<string, string | number | undefined> = {}) {
    const query = new URLSearchParams();
    Object.entries(params).forEach(([key, value]) => {
      if (value !== undefined && value !== null) {
        query.set(key, String(value));
      }
    });
    const qs = query.toString();
    return this.request('/items' + (qs ? `?${qs}` : ''));
  }

  bloomLevels() {
    return this.request('/bloom/levels');
  }

  bloomItems(level: string) {
    return this.request(`/bloom/items?level=${encodeURIComponent(level)}`);
  }

  reviewQueue(params: { pack_id?: number; status?: 'pending' | 'approved' | 'rejected' } = {}) {
    const query = new URLSearchParams();
    if (params.pack_id !== undefined) {
      query.set('pack_id', String(params.pack_id));
    }
    if (params.status) {
      query.set('status', params.status);
    }
    const qs = query.toString();
    return this.request<ReviewItem[]>(`/admin/review/queue${qs ? `?${qs}` : ''}`);
  }

  approveItem(id: number, reviewer_id?: number) {
    return this.request(`/admin/review/items/${id}/approve${
      reviewer_id ? `?reviewer_id=${reviewer_id}` : ''
    }`, {
      method: 'POST',
    });
  }

  rejectItem(id: number, body: { reason?: string; reviewer_id?: number } = {}) {
    const query = new URLSearchParams();
    if (body.reason) query.set('reason', body.reason);
    if (body.reviewer_id !== undefined) query.set('reviewer_id', String(body.reviewer_id));
    const qs = query.toString();
    return this.request(`/admin/review/items/${id}/reject${qs ? `?${qs}` : ''}`, {
      method: 'POST',
    });
  }

  bulkApprove(body: { ids: number[]; reviewer_id?: number }) {
    const query = body.reviewer_id !== undefined ? `?reviewer_id=${body.reviewer_id}` : '';
    return this.request('/admin/review/bulk-approve' + query, {
      method: 'POST',
      body: JSON.stringify({ ids: body.ids }),
    });
  }

  trainPack(pack_id: number) {
    return this.request(`/admin/train/pack?pack_id=${pack_id}`, {
      method: 'POST',
    });
  }
}
