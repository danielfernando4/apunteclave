import { apiRequest } from '@/api/client';

const BASE = '/conexi_n_de_la_clave_de_deepseek';

export type ConnectionState =
  | 'activa'
  | 'invalida'
  | 'pendiente_validacion'
  | 'no_configurada';

export interface ConnectionStatus {
  status: ConnectionState;
  key_fingerprint: string | null;
  last_validated_at: string | null;
  guidance: string;
  configured: boolean;
}

export interface KeyRegistered {
  status: ConnectionState;
  key_fingerprint: string;
  message: string;
}

export interface ValidationResult {
  status: ConnectionState;
  message: string;
}

export interface Consumption {
  tokens_used: number;
  cost_usd: number;
  period: string;
  key_fingerprint: string;
  message?: string | null;
}

export function registerKey(apiKey: string): Promise<KeyRegistered> {
  return apiRequest<KeyRegistered>(`${BASE}/clave`, {
    method: 'POST',
    body: JSON.stringify({ api_key: apiKey }),
  });
}

export function getStatus(): Promise<ConnectionStatus> {
  return apiRequest<ConnectionStatus>(`${BASE}/estado`);
}

export function validateKey(): Promise<ValidationResult> {
  return apiRequest<ValidationResult>(`${BASE}/validar`, { method: 'POST' });
}

export function replaceKey(apiKey: string): Promise<KeyRegistered> {
  return apiRequest<KeyRegistered>(`${BASE}/clave`, {
    method: 'PUT',
    body: JSON.stringify({ api_key: apiKey }),
  });
}

export function revokeKey(): Promise<void> {
  return apiRequest<void>(`${BASE}/clave`, { method: 'DELETE' });
}

export function getConsumption(): Promise<Consumption> {
  return apiRequest<Consumption>(`${BASE}/consumo`);
}
