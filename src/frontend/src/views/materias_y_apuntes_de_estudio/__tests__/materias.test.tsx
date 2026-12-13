import { cleanup, render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import type { ReactNode } from 'react';
import { MemoryRouter } from 'react-router-dom';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';

import { apiRequest } from '@/api/client';
import type { Subject, User } from '@/api/types';

import { AuthContext, type AuthContextValue } from '../../acceso_perfil_de_estudio_y_administraci_n_de_cuentas/AuthContext';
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

function makeSubject(overrides: Partial<Subject> = {}): Subject {
  return {
    id: 1,
    owner_user_id: 2,
    name: 'Matemáticas',
    created_at: '2026-01-02T00:00:00Z',
    updated_at: '2026-01-02T00:00:00Z',
    ...overrides,
  };
}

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

function renderView(ui: ReactNode) {
  return render(
    <AuthContext.Provider value={buildAuth()}>
      <MemoryRouter initialEntries={['/materias']}>{ui}</MemoryRouter>
    </AuthContext.Provider>,
  );
}

beforeEach(() => {
  apiMock.mockReset();
});

afterEach(() => {
  cleanup();
});

describe('materias', () => {
  it('test_ui_req_01_create_subject_flow', async () => {
    const user = userEvent.setup();
    const created = makeSubject({ id: 5, name: 'Matemáticas' });
    apiMock.mockImplementation(async (path: string, options?: RequestInit) => {
      const method = (options?.method || 'GET').toUpperCase();
      if (path.endsWith('/materias') && method === 'POST') {
        return created as never;
      }
      return [] as never;
    });

    renderView(<MateriasView />);
    await screen.findByTestId('materias-list');
    await user.click(screen.getByRole('button', { name: 'Nueva materia' }));
    await user.type(screen.getByLabelText('Nombre de la materia'), 'Matemáticas');
    await user.click(screen.getByRole('button', { name: 'Guardar materia' }));

    expect(await screen.findByText('Matemáticas')).toBeInTheDocument();
    expect(apiMock).toHaveBeenCalledWith(
      '/materias_y_apuntes_de_estudio/materias',
      expect.objectContaining({ method: 'POST' }),
    );
  });

  it('test_ui_req_02_rename_subject_flow', async () => {
    const user = userEvent.setup();
    const original = makeSubject({ id: 1, name: 'Matemáticas' });
    const renamed = makeSubject({ id: 1, name: 'Matemáticas Avanzadas' });
    apiMock.mockImplementation(async (path: string, options?: RequestInit) => {
      const method = (options?.method || 'GET').toUpperCase();
      if (method === 'PATCH') {
        return renamed as never;
      }
      return [original] as never;
    });

    renderView(<MateriasView />);
    expect(await screen.findByText('Matemáticas')).toBeInTheDocument();
    await user.click(screen.getByRole('button', { name: 'Renombrar' }));
    const input = screen.getByLabelText('Nombre de la materia');
    await user.clear(input);
    await user.type(input, 'Matemáticas Avanzadas');
    await user.click(screen.getByRole('button', { name: 'Guardar cambios' }));

    expect(await screen.findByText('Matemáticas Avanzadas')).toBeInTheDocument();
  });

  it('test_ui_req_03_delete_subject_flow', async () => {
    const user = userEvent.setup();
    const subject = makeSubject({ id: 3, name: 'Física' });
    apiMock.mockImplementation(async (path: string, options?: RequestInit) => {
      const method = (options?.method || 'GET').toUpperCase();
      if (path.endsWith('/apuntes/count')) {
        return { count: 2 } as never;
      }
      if (method === 'DELETE') {
        return undefined as never;
      }
      return [subject] as never;
    });

    renderView(<MateriasView />);
    expect(await screen.findByText('Física')).toBeInTheDocument();
    await user.click(screen.getByTestId('btn-eliminar-materia'));

    const dialog = await screen.findByTestId('confirmar-eliminar-materia');
    await waitFor(() => expect(dialog).toHaveTextContent('2 apunte(s)'));
    await user.click(screen.getByRole('button', { name: 'Confirmar' }));

    await waitFor(() => expect(screen.queryByText('Física')).not.toBeInTheDocument());
  });
});
