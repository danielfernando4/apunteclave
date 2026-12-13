import type { AccountStatus } from '@/api/types';

export const STATUS_LABELS: Record<AccountStatus, string> = {
  pending: 'Pendiente',
  approved: 'Aprobada',
  cancelled: 'Cancelada',
  deleted: 'Eliminada',
};

export const STATUS_BADGE_CLASSES: Record<AccountStatus, string> = {
  pending: 'bg-amber-100 text-amber-800 border border-amber-200',
  approved: 'bg-emerald-100 text-emerald-800 border border-emerald-200',
  cancelled: 'bg-rose-100 text-rose-800 border border-rose-200',
  deleted: 'bg-slate-200 text-slate-700 border border-slate-300',
};

export const FIELD_LABELS: Record<string, string> = {
  full_name: 'Nombre',
  email: 'Correo electrónico',
  password: 'Contraseña',
  password_confirm: 'Confirmar contraseña',
  education_level: 'Nivel educativo',
  subjects: 'Materias de interés',
};

export function statusLabel(status: AccountStatus): string {
  return STATUS_LABELS[status] ?? status;
}

export function fieldLabel(field: string): string {
  return FIELD_LABELS[field] ?? field.replace(/_/g, ' ');
}

export function errorStatus(error: unknown): number | undefined {
  const status = (error as { status?: unknown } | null)?.status;
  return typeof status === 'number' ? status : undefined;
}

export function extractFieldErrors(error: unknown): Record<string, string> {
  const result: Record<string, string> = {};
  const detail = (error as { detail?: unknown } | null)?.detail;
  if (Array.isArray(detail)) {
    for (const item of detail) {
      if (item && typeof item === 'object') {
        const record = item as { field?: unknown; loc?: unknown; msg?: unknown };
        let field: string | undefined;
        if (typeof record.field === 'string') {
          field = record.field;
        } else if (Array.isArray(record.loc) && record.loc.length > 0) {
          field = String(record.loc[record.loc.length - 1]);
        }
        if (field && field !== 'body') {
          result[field] = typeof record.msg === 'string' ? record.msg : 'Valor no válido';
        }
      }
    }
  }
  return result;
}

export function extractDetail(error: unknown, fallback: string): string {
  const detail = (error as { detail?: unknown } | null)?.detail;
  if (typeof detail === 'string' && detail.trim()) {
    return detail;
  }
  if (Array.isArray(detail)) {
    const messages = detail
      .map((item) => (item && typeof item === 'object' ? (item as { msg?: unknown }).msg : undefined))
      .filter((msg): msg is string => typeof msg === 'string' && msg.trim().length > 0);
    if (messages.length > 0) {
      return messages.join('. ');
    }
  }
  const message = (error as { message?: unknown } | null)?.message;
  if (typeof message === 'string' && message && !message.startsWith('API error')) {
    return message;
  }
  return fallback;
}

export function formatDate(value?: string | null): string {
  if (!value) {
    return '—';
  }
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) {
    return value;
  }
  return new Intl.DateTimeFormat('es', { dateStyle: 'medium' }).format(date);
}

export const INPUT_CLASSES =
  'w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm text-slate-900 shadow-sm focus:border-indigo-500 focus:outline-none focus:ring-2 focus:ring-indigo-200 disabled:bg-slate-100';

export const LABEL_CLASSES = 'mb-1 block text-sm font-medium text-slate-700';

export const PRIMARY_BUTTON_CLASSES =
  'inline-flex items-center justify-center gap-2 rounded-lg bg-indigo-600 px-4 py-2 text-sm font-semibold text-white shadow-sm transition hover:bg-indigo-700 focus:outline-none focus:ring-2 focus:ring-indigo-300 disabled:cursor-not-allowed disabled:opacity-60';

export const SECONDARY_BUTTON_CLASSES =
  'inline-flex items-center justify-center gap-2 rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-sm font-medium text-slate-700 shadow-sm transition hover:bg-slate-50 focus:outline-none focus:ring-2 focus:ring-indigo-200 disabled:cursor-not-allowed disabled:opacity-50';
