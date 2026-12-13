import { cleanup, render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import type { ReactNode } from 'react';
import { MemoryRouter, Route, Routes } from 'react-router-dom';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';

import { apiRequest } from '@/api/client';
import type { Note, Subject, User } from '@/api/types';

import { AuthContext, type AuthContextValue } from '../../acceso_perfil_de_estudio_y_administraci_n_de_cuentas/AuthContext';
import { ProtectedLayout } from '../../acceso_perfil_de_estudio_y_administraci_n_de_cuentas/ProtectedLayout';
import BuscarApuntesView from '../BuscarApuntesView';
import MateriasView from '../MateriasView';

vi.mock('@/api/client', () => ({
  apiRequest: vi.fn(),
  setAuthToken: vi.fn(),
  getAuthToken: vi.fn(() => null),
}));

const apiMock = vi.mocked(apiRequest);

const student: User = {
  id: 2,
  email: 'estudiante@example.com',
  role: 'student',
  status: 'approved',
  full_name: 'Estudiante Uno',
  created_at: '2026-01-02T00:00:00Z',
  updated_at: '2026-01-02T00:00:00Z',
};

const subject: Subject = {
  id: 1,
  owner_user_id: 2,
  name: 'Matemáticas Avanzadas',
  created_at: '2026-01-02T00:00:00Z',
  updated_at: '2026-01-02T00:00:00Z',
};

const note: Note = {
  id: 10,
  subject_id: 1,
  owner_user_id: 2,
  title: 'Derivadas parciales',
  content: 'Regla de la cadena, derivadas parciales y gradiente.',
  note_date: '2024-05-10',
  created_at: '2024-05-10T00:00:00Z',
  updated_at: '2024-05-10T00:00:00Z',
};

function buildAuth(overrides: Partial<AuthContextValue> = {}): AuthContextValue {
  return {
    user: student,
    loading: false,
    setUser: vi.fn(),
    refresh: vi.fn(async () => student),
    logout: vi.fn(async () => undefined),
    ...overrides,
  };
}

function renderSearch(ui: ReactNode, user: User | null = student) {
  return render(
    <AuthContext.Provider value={buildAuth({ user })}>
      <MemoryRouter initialEntries={['/apuntes/buscar']}>{ui}</MemoryRouter>
    </AuthContext.Provider>,
  );
}

beforeEach(() => {
  apiMock.mockReset();
});

afterEach(() => {
  cleanup();
});

describe('búsqueda y privacidad', () => {
  it('test_ui_req_07_search_flow', async () => {
    const user = userEvent.setup();
    apiMock.mockImplementation(async (path: string) => {
      if (path.endsWith('/materias')) {
        return [subject] as never;
      }
      if (path.includes('/apuntes')) {
        if (path.includes('q=gradiente') || path.includes('materia_id=1')) {
          return { items: [note], total: 1 } as never;
        }
        return { items: [], total: 0 } as never;
      }
      return { items: [], total: 0 } as never;
    });

    renderSearch(<BuscarApuntesView />);
    expect(await screen.findByTestId('apuntes-empty')).toBeInTheDocument();

    await user.type(screen.getByLabelText('Palabra clave'), 'gradiente');
    await user.click(screen.getByRole('button', { name: 'Buscar' }));
    expect(await screen.findByText('Derivadas parciales')).toBeInTheDocument();

    await user.selectOptions(screen.getByLabelText('Materia'), '1');
    expect(await screen.findByText('Derivadas parciales')).toBeInTheDocument();
  });

  it('test_ui_req_08_privacy_flow', async () => {
    render(
      <AuthContext.Provider value={buildAuth({ user: null })}>
        <MemoryRouter initialEntries={['/materias']}>
          <Routes>
            <Route element={<ProtectedLayout />}>
              <Route path="/materias" element={<MateriasView />} />
            </Route>
            <Route path="/login" element={<div>login-target</div>} />
          </Routes>
        </MemoryRouter>
      </AuthContext.Provider>,
    );
    expect(await screen.findByText('login-target')).toBeInTheDocument();

    cleanup();
    const pendingUser: User = { ...student, status: 'pending' };
    renderSearch(<BuscarApuntesView />, pendingUser);
    expect(await screen.findByTestId('access-denied')).toBeInTheDocument();
  });
});
