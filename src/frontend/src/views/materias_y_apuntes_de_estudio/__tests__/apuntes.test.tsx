import { cleanup, render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import type { ReactNode } from 'react';
import { MemoryRouter, Route, Routes } from 'react-router-dom';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';

import { apiRequest } from '@/api/client';
import type { Note, Subject, User } from '@/api/types';

import { AuthContext, type AuthContextValue } from '../../acceso_perfil_de_estudio_y_administraci_n_de_cuentas/AuthContext';
import ApuntesView from '../ApuntesView';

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

function makeNote(overrides: Partial<Note> = {}): Note {
  return {
    id: 10,
    subject_id: 1,
    owner_user_id: 2,
    title: 'Derivadas parciales',
    content: 'Regla de la cadena y derivadas parciales de segundo orden.',
    note_date: '2024-05-10',
    created_at: '2024-05-10T00:00:00Z',
    updated_at: '2024-05-10T00:00:00Z',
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
      <MemoryRouter initialEntries={['/materias/1/apuntes']}>
        <Routes>
          <Route path="/materias/:materiaId/apuntes" element={ui} />
        </Routes>
      </MemoryRouter>
    </AuthContext.Provider>,
  );
}

beforeEach(() => {
  apiMock.mockReset();
});

afterEach(() => {
  cleanup();
});

describe('apuntes', () => {
  it('test_ui_req_04_create_note_flow', async () => {
    const user = userEvent.setup();
    const created = makeNote({ id: 11 });
    apiMock.mockImplementation(async (path: string, options?: RequestInit) => {
      const method = (options?.method || 'GET').toUpperCase();
      if (method === 'POST') {
        return created as never;
      }
      if (path.endsWith('/apuntes')) {
        return [] as never;
      }
      return subject as never;
    });

    renderView(<ApuntesView />);
    expect(await screen.findByTestId('apuntes-title')).toHaveTextContent(
      'Matemáticas Avanzadas',
    );
    await user.click(screen.getByRole('button', { name: 'Nuevo apunte' }));
    await user.type(screen.getByLabelText('Título del apunte'), 'Derivadas parciales');
    await user.type(
      screen.getByLabelText('Contenido'),
      'Regla de la cadena y derivadas parciales.',
    );
    await user.type(screen.getByLabelText('Fecha'), '2024-05-10');
    await user.click(screen.getByRole('button', { name: 'Guardar apunte' }));

    expect(await screen.findByText('Derivadas parciales')).toBeInTheDocument();
  });

  it('test_ui_req_05_edit_flow', async () => {
    const user = userEvent.setup();
    const original = makeNote();
    const updated = makeNote({
      content: 'Regla de la cadena, derivadas parciales y gradiente.',
    });
    apiMock.mockImplementation(async (path: string, options?: RequestInit) => {
      const method = (options?.method || 'GET').toUpperCase();
      if (method === 'PUT') {
        return updated as never;
      }
      if (path.endsWith('/apuntes')) {
        return [original] as never;
      }
      return subject as never;
    });

    renderView(<ApuntesView />);
    expect(await screen.findByText('Derivadas parciales')).toBeInTheDocument();
    await user.click(screen.getByRole('button', { name: 'Editar' }));
    const content = screen.getByLabelText('Contenido');
    await user.clear(content);
    await user.type(content, 'Regla de la cadena, derivadas parciales y gradiente.');
    await user.click(screen.getByTestId('apunte-edit-submit'));

    expect(await screen.findByTestId('apunte-edit-success')).toBeInTheDocument();
    expect(await screen.findByText(/gradiente/)).toBeInTheDocument();
  });

  it('test_ui_req_06_delete_flow', async () => {
    const user = userEvent.setup();
    const note = makeNote();
    apiMock.mockImplementation(async (path: string, options?: RequestInit) => {
      const method = (options?.method || 'GET').toUpperCase();
      if (method === 'DELETE') {
        return undefined as never;
      }
      if (path.endsWith('/apuntes')) {
        return [note] as never;
      }
      return subject as never;
    });

    renderView(<ApuntesView />);
    expect(await screen.findByText('Derivadas parciales')).toBeInTheDocument();
    await user.click(screen.getByRole('button', { name: 'Eliminar' }));
    expect(await screen.findByTestId('apunte-delete-confirm')).toBeInTheDocument();
    await user.click(screen.getByRole('button', { name: 'Confirmar' }));

    expect(await screen.findByTestId('apunte-delete-success')).toBeInTheDocument();
    await waitFor(() =>
      expect(screen.queryByText('Derivadas parciales')).not.toBeInTheDocument(),
    );
  });
});
