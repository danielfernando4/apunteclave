import { apiRequest } from '@/api/client';
import type {
  Account,
  Profile,
  SessionResponse,
  SetupStatus,
  StudySpace,
  User,
} from '@/api/types';

const BASE = '/acceso_perfil_de_estudio_y_administraci_n_de_cuentas';

export interface SetupPayload {
  full_name: string;
  email: string;
  password: string;
  password_confirm?: string;
}

export interface RegisterPayload {
  full_name: string;
  email: string;
  password: string;
  password_confirm?: string;
  education_level: string;
  subjects: string[];
}

export interface LoginPayload {
  email: string;
  password: string;
}

export interface ProfilePayload {
  full_name: string;
  education_level: string;
  subjects: string[];
}

export function getSetupStatus(): Promise<SetupStatus> {
  return apiRequest<SetupStatus>(`${BASE}/setup-status`);
}

export function runSetup(payload: SetupPayload): Promise<SessionResponse> {
  return apiRequest<SessionResponse>(`${BASE}/setup`, {
    method: 'POST',
    body: JSON.stringify(payload),
  });
}

export function registerAccount(payload: RegisterPayload): Promise<User> {
  return apiRequest<User>(`${BASE}/auth/register`, {
    method: 'POST',
    body: JSON.stringify(payload),
  });
}

export function loginUser(payload: LoginPayload): Promise<SessionResponse> {
  return apiRequest<SessionResponse>(`${BASE}/auth/login`, {
    method: 'POST',
    body: JSON.stringify(payload),
  });
}

export function logoutUser(): Promise<void> {
  return apiRequest<void>(`${BASE}/auth/logout`, { method: 'POST' });
}

export function getMe(): Promise<User> {
  return apiRequest<User>(`${BASE}/me`);
}

export function getProfile(): Promise<Profile> {
  return apiRequest<Profile>(`${BASE}/perfil`);
}

export function updateProfile(payload: ProfilePayload): Promise<Profile> {
  return apiRequest<Profile>(`${BASE}/perfil`, {
    method: 'PUT',
    body: JSON.stringify(payload),
  });
}

export function getSpace(userId?: number): Promise<StudySpace> {
  const path = typeof userId === 'number' ? `${BASE}/espacio/${userId}` : `${BASE}/espacio`;
  return apiRequest<StudySpace>(path);
}

export function listAccounts(): Promise<Account[]> {
  return apiRequest<Account[]>(`${BASE}/admin/cuentas`);
}

export function getAccount(accountId: number): Promise<Account> {
  return apiRequest<Account>(`${BASE}/admin/cuentas/${accountId}`);
}

export function approveAccount(accountId: number): Promise<Account> {
  return apiRequest<Account>(`${BASE}/admin/cuentas/${accountId}/aprobar`, {
    method: 'POST',
  });
}

export function cancelAccount(accountId: number): Promise<Account> {
  return apiRequest<Account>(`${BASE}/admin/cuentas/${accountId}/cancelar`, {
    method: 'POST',
  });
}

export function deleteAccount(accountId: number): Promise<Account> {
  return apiRequest<Account>(`${BASE}/admin/cuentas/${accountId}`, {
    method: 'DELETE',
  });
}
