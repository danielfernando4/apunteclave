import { cleanup, render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import type { ReactNode } from 'react';
import { MemoryRouter } from 'react-router-dom';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';

import { apiRequest } from '@/api/client';
import type { Account, User } from '@/api/types';

import { AuthContext, type AuthContextValue } from '../AuthContext';
import AdminCuentasView from '../AdminCuentasView';
import EspacioEstudioView from '../EspacioEstudioView';
import LoginView from '../LoginView';
import PerfilView from '../PerfilView';

vi.mock('@/api/client', () => ({
  apiRequest: vi.fn(),
  setAuthToken: vi.fn(),
  getAuthToken: vi.fn(() => null),
}));

const apiMock = vi.mocked(apiRequest);

const adminUser: User = {
  id: 1,
  email: 'admin@example.com',
  role: 'admin',
  status: 'approved',
  full_name: 'Administrador Principal',
  created_at: '2026-01-01T00:00:00Z',
  updated_at: '2026-01-01T00:00:00Z',
};

const studentUser: User = {
  id: 2,
  email: 'estudiante1@example.com',
  role: 'student',
  status: 'approved',
  full_name: 'Estudiante Uno',
  created_at: '2026-01-02T00:00:00Z',
  updated_at: '2026-01-02T00:00:00Z',
};

function makeAccount(overrides: Partial<Account> = {}): Account {
  return {
    id: 2,
    email: 'estudiante1@example.com',
    full_name: 'Estudiante Uno',
    role: 'student',
    status: 'pending',
    education_level: 'Secundaria',
    subjects: ['Matemáticas'],
    created_at: '2026-01-02T00:00:00Z',
    updated_at: '2026-01-02T00:00:00Z',
    deleted_at: null,
    status_history: [],
    ...overrides,
  };
}

function buildAuth(user: User | null, overrides: Partial<AuthContextValue> = {}): AuthContextValue {
  return {
    user,
    loading: false,
    setUser: vi.fn(),
    refresh: vi.fn(async () => user),
    logout: vi.fn(async () => undefined),
    ...overrides,
  };
}

function renderWithAuth(
  ui: ReactNode,
  user: User | null = adminUser,
  initialPath = '/',
) {
  return render(
    <AuthContext.Provider value={buildAuth(user)}>
      <MemoryRouter initialEntries={[initialPath]}>{ui}</MemoryRouter>
    </AuthContext.Provider>,
  );
}

function httpError(status: number, detail: unknown): Error {
  const error = new Error(String(detail)) as Error & { status?: number; detail?: unknown };
  error.status = status;
  error.detail = detail;
  return error;
}

beforeEach(() => {
  apiMock.mockReset();
});

afterEach(() => {
  cleanup();
});

describe('flujos de espacio, perfil y administración', () => {
  it('test_ui_req_05_flow_approved_access', async () => {
    apiMock.mockImplementation(async () => ({
      id: 10,
      user_id: 2,
      created_at: '2026-01-02T00:00:00Z',
      items: [
        { id: 1, title: 'Apunte propio', created_at: '2026-01-03T00:00:00Z' },
      ],
    }) as never);
    renderWithAuth(<EspacioEstudioView />, studentUser, '/espacio');
    expect(await screen.findByTestId('espacio-panel')).toBeInTheDocument();
    expect(screen.getByTestId('espacio-contenido-list')).toHaveTextContent('Apunte propio');
  });

  it('test_ui_req_05_flow_blocked_message', async () => {
    apiMock.mockImplementation(async () => {
      throw httpError(403, 'La cuenta no está habilitada');
    });
    renderWithAuth(<EspacioEstudioView />, { ...studentUser, status: 'cancelled' }, '/espacio');
    expect(await screen.findByTestId('espacio-bloqueado')).toBeInTheDocument();
  });

  it('test_ui_req_06_flow_update_profile', async () => {
    const user = userEvent.setup();
    const profile = {
      user_id: 2,
      full_name: 'Estudiante Uno',
      education_level: 'Secundaria',
      subjects: ['Matemáticas', 'Historia'],
      updated_at: '2026-01-02T00:00:00Z',
    };
    apiMock.mockImplementation(async (_path: string, options?: RequestInit) => {
      if (options?.method === 'PUT') {
        return { ...profile, full_name: 'Estudiante Uno Actualizado', education_level: 'Universidad', subjects: ['Física', 'Química'] } as never;
      }
      return profile as never;
    });
    renderWithAuth(<PerfilView />, studentUser, '/perfil');
    const nameInput = await screen.findByDisplayValue('Estudiante Uno');
    await user.clear(nameInput);
    await user.type(nameInput, 'Estudiante Uno Actualizado');
    const levelInput = screen.getByLabelText('Nivel educativo');
    await user.clear(levelInput);
    await user.type(levelInput, 'Universidad');
    const subjectsInput = screen.getByLabelText('Materias de interés');
    await user.clear(subjectsInput);
    await user.type(subjectsInput, 'Física, Química');
    await user.click(screen.getByRole('button', { name: 'Guardar cambios' }));
    expect(await screen.findByTestId('perfil-success')).toHaveTextContent('Perfil actualizado');
  });

  it('test_ui_req_06_flow_validation_errors', async () => {
    const user = userEvent.setup();
    apiMock.mockImplementation(async (_path: string, options?: RequestInit) => {
      if (options?.method === 'PUT') {
        throw httpError(422, [{ field: 'full_name', msg: 'El campo nombre es obligatorio' }]);
      }
      return {
        user_id: 2,
        full_name: 'Estudiante Uno',
        education_level: 'Secundaria',
        subjects: ['Matemáticas'],
        updated_at: '2026-01-02T00:00:00Z',
      } as never;
    });
    renderWithAuth(<PerfilView />, studentUser, '/perfil');
    await screen.findByDisplayValue('Estudiante Uno');
    await user.click(screen.getByRole('button', { name: 'Guardar cambios' }));
    expect(await screen.findByTestId('perfil-error-full_name')).toHaveTextContent(
      'El campo nombre es obligatorio',
    );
  });

  it('test_ui_req_07_flow_approve_pending', async () => {
    const user = userEvent.setup();
    let listCalls = 0;
    apiMock.mockImplementation(async (path: string) => {
      if (path.endsWith('/aprobar')) {
        return makeAccount({ status: 'approved' }) as never;
      }
      listCalls += 1;
      return [makeAccount({ status: listCalls === 1 ? 'pending' : 'approved' })] as never;
    });
    renderWithAuth(<AdminCuentasView />, adminUser, '/admin/cuentas');
    await screen.findByTestId('account-row-estudiante1@example.com');
    expect(screen.getByText('Pendiente')).toBeInTheDocument();
    await user.click(screen.getByTestId('approve-estudiante1@example.com'));
    await waitFor(() => expect(screen.getByTestId('estado-2')).toHaveTextContent('Aprobada'));
  });

  it('test_ui_req_07_flow_approve_conflict_error', async () => {
    const user = userEvent.setup();
    apiMock.mockImplementation(async (path: string) => {
      if (path.endsWith('/aprobar')) {
        throw httpError(409, 'La cuenta no es aprobable en su estado actual');
      }
      return [makeAccount({ status: 'pending' })] as never;
    });
    renderWithAuth(<AdminCuentasView />, adminUser, '/admin/cuentas');
    await screen.findByTestId('account-row-estudiante1@example.com');
    await user.click(screen.getByTestId('approve-estudiante1@example.com'));
    expect(await screen.findByTestId('aprobar-error')).toHaveTextContent(
      'La cuenta no es aprobable en su estado actual',
    );
  });

  it('test_ui_req_08_flow_cancel_account', async () => {
    const user = userEvent.setup();
    let listCalls = 0;
    apiMock.mockImplementation(async (path: string) => {
      if (path.endsWith('/cancelar')) {
        return makeAccount({ status: 'cancelled' }) as never;
      }
      listCalls += 1;
      return [makeAccount({ status: listCalls === 1 ? 'approved' : 'cancelled' })] as never;
    });
    renderWithAuth(<AdminCuentasView />, adminUser, '/admin/cuentas');
    await screen.findByTestId('account-row-estudiante1@example.com');
    await user.click(screen.getByTestId('cancel-estudiante1@example.com'));
    await waitFor(() => expect(screen.getByTestId('estado-2')).toHaveTextContent('Cancelada'));
  });

  it('test_ui_req_08_flow_cancelled_login_error', async () => {
    const user = userEvent.setup();
    apiMock.mockImplementation(async () => {
      throw httpError(403, 'La cuenta no está habilitada');
    });
    renderWithAuth(<LoginView />, null, '/login');
    await user.type(screen.getByLabelText('Correo electrónico'), 'estudiante1@example.com');
    await user.type(screen.getByLabelText('Contraseña'), 'Estudio2024');
    await user.click(screen.getByRole('button', { name: 'Iniciar sesión' }));
    expect(await screen.findByTestId('login-error')).toHaveTextContent(
      'Tu cuenta no está habilitada',
    );
  });

  it('test_ui_req_09_delete_flow', async () => {
    const user = userEvent.setup();
    let listCalls = 0;
    apiMock.mockImplementation(async (_path: string, options?: RequestInit) => {
      if (options?.method === 'DELETE') {
        return makeAccount({ status: 'deleted' }) as never;
      }
      listCalls += 1;
      return [makeAccount({ status: listCalls === 1 ? 'approved' : 'deleted' })] as never;
    });
    renderWithAuth(<AdminCuentasView />, adminUser, '/admin/cuentas');
    await screen.findByTestId('account-row-estudiante1@example.com');
    await user.click(screen.getByTestId('btn-eliminar-2'));
    await screen.findByTestId('confirmar-eliminar');
    await user.click(screen.getByTestId('confirmar-eliminar'));
    expect(await screen.findByTestId('mensaje-eliminada')).toHaveTextContent(
      'Cuenta eliminada correctamente',
    );
  });

  it('test_ui_req_09_delete_conflict_message', async () => {
    const user = userEvent.setup();
    apiMock.mockImplementation(async (_path: string, options?: RequestInit) => {
      if (options?.method === 'DELETE') {
        throw httpError(409, 'La cuenta ya fue eliminada');
      }
      return [makeAccount({ status: 'approved' })] as never;
    });
    renderWithAuth(<AdminCuentasView />, adminUser, '/admin/cuentas');
    await screen.findByTestId('account-row-estudiante1@example.com');
    await user.click(screen.getByTestId('btn-eliminar-2'));
    await screen.findByTestId('confirmar-eliminar');
    await user.click(screen.getByTestId('confirmar-eliminar'));
    expect(await screen.findByTestId('error-eliminar')).toHaveTextContent(
      'La cuenta ya fue eliminada',
    );
  });

  it('test_ui_req_10_list_flow', async () => {
    apiMock.mockImplementation(async () => [
      makeAccount({ id: 2, email: 'pendiente@example.com', status: 'pending' }),
      makeAccount({ id: 3, email: 'aprobada@example.com', status: 'approved' }),
    ] as never);
    renderWithAuth(<AdminCuentasView />, adminUser, '/admin/cuentas');
    expect(await screen.findByTestId('cuentas-table')).toBeInTheDocument();
    expect(screen.getByTestId('estado-2')).toHaveTextContent('Pendiente');
    expect(screen.getByTestId('estado-3')).toHaveTextContent('Aprobada');
  });

  it('test_ui_req_10_not_found_message', async () => {
    const user = userEvent.setup();
    apiMock.mockImplementation(async (path: string) => {
      if (path.endsWith('/admin/cuentas/2')) {
        throw httpError(404, 'La cuenta no fue encontrada');
      }
      return [makeAccount()] as never;
    });
    renderWithAuth(<AdminCuentasView />, adminUser, '/admin/cuentas');
    await screen.findByTestId('account-row-estudiante1@example.com');
    await user.click(screen.getByTestId('btn-detalle-2'));
    expect(await screen.findByTestId('error-cuenta-no-encontrada')).toHaveTextContent(
      'La cuenta no fue encontrada',
    );
  });
});
