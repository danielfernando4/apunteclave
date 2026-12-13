import { cleanup, render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import type { ReactNode } from 'react';
import { MemoryRouter, Route, Routes, useLocation } from 'react-router-dom';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';

import { apiRequest, setAuthToken } from '@/api/client';
import type { User } from '@/api/types';

import { AuthContext, type AuthContextValue } from '../AuthContext';
import { LogoutButton } from '../ProtectedLayout';
import LoginView from '../LoginView';
import RegisterView from '../RegisterView';
import SetupView from '../SetupView';

vi.mock('@/api/client', () => ({
  apiRequest: vi.fn(),
  setAuthToken: vi.fn(),
  getAuthToken: vi.fn(() => null),
}));

const apiMock = vi.mocked(apiRequest);
const setTokenMock = vi.mocked(setAuthToken);

const adminUser: User = {
  id: 1,
  email: 'admin@example.com',
  role: 'admin',
  status: 'approved',
  full_name: 'Administrador Principal',
  created_at: '2026-01-01T00:00:00Z',
  updated_at: '2026-01-01T00:00:00Z',
};

function buildAuth(overrides: Partial<AuthContextValue> = {}): AuthContextValue {
  return {
    user: null,
    loading: false,
    setUser: vi.fn(),
    refresh: vi.fn(async () => null),
    logout: vi.fn(async () => undefined),
    ...overrides,
  };
}

function renderWithAuth(
  ui: ReactNode,
  initialPath = '/',
  authOverrides: Partial<AuthContextValue> = {},
) {
  return render(
    <AuthContext.Provider value={buildAuth(authOverrides)}>
      <MemoryRouter initialEntries={[initialPath]}>{ui}</MemoryRouter>
    </AuthContext.Provider>,
  );
}

function AdminDestination() {
  return <div>admin-target</div>;
}

function ProfileDestination() {
  return <div>perfil-target</div>;
}

function LoginDestination() {
  const location = useLocation();
  const message = (location.state as { message?: string } | null)?.message;
  return <div>{message ?? 'login-target'}</div>;
}

function setupRoutes() {
  return (
    <Routes>
      <Route path="/setup" element={<SetupView />} />
      <Route path="/admin/cuentas" element={<AdminDestination />} />
    </Routes>
  );
}

function loginRoutes() {
  return (
    <Routes>
      <Route path="/login" element={<LoginView />} />
      <Route path="/admin/cuentas" element={<AdminDestination />} />
      <Route path="/perfil" element={<ProfileDestination />} />
    </Routes>
  );
}

beforeEach(() => {
  apiMock.mockReset();
  setTokenMock.mockReset();
});

afterEach(() => {
  cleanup();
});

describe('flujos de autenticación', () => {
  it('test_ui_req_01_setup_flow', async () => {
    const user = userEvent.setup();
    apiMock.mockImplementation(async (path: string) => {
      if (path.endsWith('/setup-status')) {
        return { completed: false } as never;
      }
      return {
        access_token: 'token-admin',
        token_type: 'bearer',
        user: adminUser,
      } as never;
    });
    renderWithAuth(setupRoutes(), '/setup');
    await screen.findByTestId('setup-form');
    await user.type(screen.getByLabelText('Nombre completo'), 'Administrador Principal');
    await user.type(screen.getByLabelText('Correo electrónico'), 'admin@example.com');
    await user.type(screen.getByLabelText('Contraseña'), 'AdminSegura2024');
    await user.type(screen.getByLabelText('Confirmar contraseña'), 'AdminSegura2024');
    await user.click(screen.getByRole('button', { name: 'Crear administrador' }));
    await screen.findByText('admin-target');
    expect(setTokenMock).toHaveBeenCalledWith('token-admin');

    cleanup();
    apiMock.mockReset();
    apiMock.mockImplementation(async () => ({ completed: true }) as never);
    renderWithAuth(setupRoutes(), '/setup');
    await screen.findByText('La configuración inicial ya fue completada');

    cleanup();
    apiMock.mockReset();
    apiMock.mockImplementation(async (path: string) => {
      if (path.endsWith('/setup-status')) {
        return { completed: false } as never;
      }
      const rejection = new Error('invalid') as Error & {
        status?: number;
        detail?: unknown;
      };
      rejection.status = 422;
      rejection.detail = [{ field: 'full_name', msg: 'El campo nombre es obligatorio' }];
      throw rejection;
    });
    renderWithAuth(setupRoutes(), '/setup');
    await screen.findByTestId('setup-form');
    await user.type(screen.getByLabelText('Nombre completo'), 'Admin');
    await user.type(screen.getByLabelText('Correo electrónico'), 'admin@example.com');
    await user.type(screen.getByLabelText('Contraseña'), 'AdminSegura2024');
    await user.type(screen.getByLabelText('Confirmar contraseña'), 'AdminSegura2024');
    await user.click(screen.getByRole('button', { name: 'Crear administrador' }));
    expect(await screen.findByTestId('setup-error-full_name')).toHaveTextContent(
      'El campo nombre es obligatorio',
    );
  });

  it('test_ui_req_02_register_flow', async () => {
    const user = userEvent.setup();
    const fillRegister = async () => {
      await user.type(screen.getByLabelText('Nombre completo'), 'Estudiante Uno');
      await user.type(screen.getByLabelText('Correo electrónico'), 'estudiante1@example.com');
      await user.type(screen.getByLabelText('Contraseña'), 'Estudio2024');
      await user.type(screen.getByLabelText('Confirmar contraseña'), 'Estudio2024');
      await user.type(screen.getByLabelText('Nivel educativo'), 'Secundaria');
      await user.type(screen.getByLabelText('Materias de interés'), 'Matemáticas, Historia');
      await user.click(screen.getByRole('button', { name: 'Solicitar acceso' }));
    };

    apiMock.mockImplementation(async () => ({ id: 2 }) as never);
    renderWithAuth(<RegisterView />, '/registro');
    await fillRegister();
    expect(await screen.findByTestId('register-success')).toHaveTextContent(
      'Solicitud recibida',
    );

    cleanup();
    apiMock.mockReset();
    apiMock.mockImplementation(async () => {
      const rejection = new Error('duplicate') as Error & { status?: number; detail?: unknown };
      rejection.status = 409;
      rejection.detail = 'El identificador ya está en uso';
      throw rejection;
    });
    renderWithAuth(<RegisterView />, '/registro');
    await fillRegister();
    expect(await screen.findByText('El identificador ya está en uso')).toBeInTheDocument();

    cleanup();
    apiMock.mockReset();
    apiMock.mockImplementation(async () => {
      const rejection = new Error('invalid') as Error & { status?: number; detail?: unknown };
      rejection.status = 422;
      rejection.detail = [{ field: 'email', msg: 'El campo correo electrónico no es válido' }];
      throw rejection;
    });
    renderWithAuth(<RegisterView />, '/registro');
    await fillRegister();
    expect(await screen.findByTestId('register-error-email')).toBeInTheDocument();
  });

  it('test_ui_req_03_login_flow', async () => {
    const user = userEvent.setup();
    const fillLogin = async () => {
      await user.type(screen.getByLabelText('Correo electrónico'), 'admin@example.com');
      await user.type(screen.getByLabelText('Contraseña'), 'AdminSegura2024');
      await user.click(screen.getByRole('button', { name: 'Iniciar sesión' }));
    };

    apiMock.mockImplementation(async () => ({
      access_token: 'token-admin',
      token_type: 'bearer',
      user: adminUser,
    }) as never);
    renderWithAuth(loginRoutes(), '/login');
    await fillLogin();
    await screen.findByText('admin-target');

    cleanup();
    apiMock.mockReset();
    const studentUser: User = {
      ...adminUser,
      id: 2,
      email: 'estudiante1@example.com',
      role: 'student',
      full_name: 'Estudiante Uno',
    };
    apiMock.mockImplementation(async () => ({
      access_token: 'token-student',
      token_type: 'bearer',
      user: studentUser,
    }) as never);
    renderWithAuth(loginRoutes(), '/login');
    await fillLogin();
    await screen.findByText('perfil-target');

    cleanup();
    apiMock.mockReset();
    apiMock.mockImplementation(async () => {
      const rejection = new Error('bad') as Error & { status?: number; detail?: unknown };
      rejection.status = 401;
      rejection.detail = 'Credenciales no válidas';
      throw rejection;
    });
    renderWithAuth(loginRoutes(), '/login');
    await fillLogin();
    expect(await screen.findByText('Credenciales no válidas')).toBeInTheDocument();

    cleanup();
    apiMock.mockReset();
    apiMock.mockImplementation(async () => {
      const rejection = new Error('pending') as Error & { status?: number; detail?: unknown };
      rejection.status = 403;
      rejection.detail = 'La cuenta está pendiente de aprobación';
      throw rejection;
    });
    renderWithAuth(loginRoutes(), '/login');
    await fillLogin();
    expect(await screen.findByText('Tu cuenta está pendiente de aprobación')).toBeInTheDocument();

    cleanup();
    apiMock.mockReset();
    apiMock.mockImplementation(async () => {
      const rejection = new Error('disabled') as Error & { status?: number; detail?: unknown };
      rejection.status = 403;
      rejection.detail = 'La cuenta no está habilitada';
      throw rejection;
    });
    renderWithAuth(loginRoutes(), '/login');
    await fillLogin();
    expect(await screen.findByText('Tu cuenta no está habilitada')).toBeInTheDocument();
  });

  it('test_ui_req_04_logout_flow', async () => {
    const user = userEvent.setup();
    const logout = vi.fn(async () => undefined);
    renderWithAuth(
      <Routes>
        <Route path="/perfil" element={<LogoutButton />} />
        <Route path="/login" element={<LoginDestination />} />
      </Routes>,
      '/perfil',
      { user: adminUser, logout },
    );
    await user.click(screen.getByRole('button', { name: 'Cerrar sesión' }));
    await waitFor(() => expect(logout).toHaveBeenCalled());
    expect(await screen.findByText('Sesión cerrada')).toBeInTheDocument();
  });
});
