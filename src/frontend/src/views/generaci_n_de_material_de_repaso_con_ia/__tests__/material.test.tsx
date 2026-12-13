import { cleanup, render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import type { ReactNode } from 'react';
import { MemoryRouter, Route, Routes } from 'react-router-dom';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';

import { apiRequest } from '@/api/client';
import type { User } from '@/api/types';

import {
  AuthContext,
  type AuthContextValue,
} from '../../acceso_perfil_de_estudio_y_administraci_n_de_cuentas/AuthContext';
import MaterialDetalleView from '../MaterialDetalleView';
import MaterialRepasoView from '../MaterialRepasoView';
import type { Material, MaterialKind } from '../moduleApi';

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

function buildAuth(): AuthContextValue {
  return {
    user: student,
    loading: false,
    setUser: vi.fn(),
    refresh: vi.fn(async () => student),
    logout: vi.fn(async () => undefined),
  };
}

function makeMaterial(
  id: number,
  kind: MaterialKind = 'guia',
  overrides: Partial<Material> = {},
): Material {
  return {
    id,
    owner_user_id: 2,
    subject_id: 1,
    kind,
    status: 'guardado',
    payload:
      kind === 'cuestionario'
        ? { questions: [{ question: '¿Qué es la célula?', options: ['A', 'B'] }] }
        : kind === 'tarjetas'
          ? { cards: [{ front: 'Frente', back: 'Reverso' }] }
          : { title: 'Guía de estudio', sections: [{ heading: 'H', body: 'B' }] },
    source_note_ids: [10],
    created_at: '2026-01-02T00:00:00Z',
    updated_at: '2026-01-02T00:00:00Z',
    saved_at: '2026-01-03T00:00:00Z',
    ...overrides,
  };
}

function renderList(ui: ReactNode) {
  return render(
    <AuthContext.Provider value={buildAuth()}>
      <MemoryRouter initialEntries={['/material-repaso']}>{ui}</MemoryRouter>
    </AuthContext.Provider>,
  );
}

function renderDetail(materialId: number) {
  return render(
    <AuthContext.Provider value={buildAuth()}>
      <MemoryRouter initialEntries={[`/material-repaso/${materialId}`]}>
        <Routes>
          <Route
            path="/material-repaso/:materialId"
            element={<MaterialDetalleView />}
          />
        </Routes>
      </MemoryRouter>
    </AuthContext.Provider>,
  );
}

function installListMock(materials: Material[], cards: Material[] = []) {
  apiMock.mockImplementation(async (path: string, options?: RequestInit) => {
    const method = (options?.method || 'GET').toUpperCase();
    if (method === 'DELETE') {
      return undefined as never;
    }
    if (path.endsWith('/materiales')) {
      return materials as never;
    }
    if (path.endsWith('/material')) {
      return materials.filter((item) => item.status === 'guardado') as never;
    }
    if (path.endsWith('/tarjetas')) {
      return cards as never;
    }
    return [] as never;
  });
}

beforeEach(() => {
  apiMock.mockReset();
});

afterEach(() => {
  cleanup();
});

describe('listado y detalle de material de repaso', () => {
  it('test_ui_req_07_save_material_flow', async () => {
    const user = userEvent.setup();
    const draft = makeMaterial(5, 'guia', {
      status: 'en_revision',
      saved_at: null,
    });
    const saved = makeMaterial(5, 'guia');
    apiMock.mockImplementation(async (path: string, options?: RequestInit) => {
      const method = (options?.method || 'GET').toUpperCase();
      if (path.endsWith('/materiales/5') && method === 'GET') {
        return draft as never;
      }
      if (path.endsWith('/materiales') && method === 'POST') {
        return saved as never;
      }
      return [] as never;
    });

    renderDetail(5);
    expect(await screen.findByTestId('material-detalle')).toBeInTheDocument();
    await user.click(screen.getByTestId('btn-guardar-detalle'));

    expect(await screen.findByTestId('material-guardado-ok')).toHaveTextContent(
      'El material de repaso quedó guardado',
    );
    expect(apiMock).toHaveBeenCalledWith(
      expect.stringContaining('/materiales'),
      expect.objectContaining({ method: 'POST' }),
    );
  });

  it('test_ui_req_08_delete_material_flow', async () => {
    const user = userEvent.setup();
    installListMock([makeMaterial(7)]);
    renderList(<MaterialRepasoView />);

    expect(await screen.findByTestId('material-item-7')).toBeInTheDocument();
    await user.click(screen.getByTestId('btn-eliminar'));
    await user.click(
      await screen.findByRole('button', { name: 'Confirmar eliminación' }),
    );

    expect(await screen.findByTestId('material-eliminado-ok')).toHaveTextContent(
      'El material de repaso fue eliminado',
    );
    expect(apiMock).toHaveBeenCalledWith(
      expect.stringContaining('/materiales/7'),
      expect.objectContaining({ method: 'DELETE' }),
    );
  });

  it('test_ui_req_10_lista_solo_propio', async () => {
    installListMock([makeMaterial(11), makeMaterial(12, 'conceptos')]);
    renderList(<MaterialRepasoView />);

    expect(await screen.findByTestId('material-item-11')).toBeInTheDocument();
    expect(await screen.findByTestId('material-item-12')).toBeInTheDocument();
    expect(screen.queryByTestId('material-item-99')).not.toBeInTheDocument();
  });

  it('test_ui_req_10_guardar_y_eliminar', async () => {
    const user = userEvent.setup();
    const material = makeMaterial(21, 'tarjetas');
    installListMock([material], [material]);
    renderList(<MaterialRepasoView />);

    expect(await screen.findByTestId('material-guardado-list')).toHaveTextContent(
      'Tarjetas de repaso',
    );
    expect(await screen.findByTestId('tarjetas-list')).toHaveTextContent(
      '1 tarjeta(s)',
    );

    await user.click(screen.getByTestId('btn-eliminar'));
    await user.click(
      await screen.findByRole('button', { name: 'Confirmar eliminación' }),
    );
    expect(await screen.findByTestId('material-eliminado-ok')).toHaveTextContent(
      'El material de repaso fue eliminado',
    );
  });
});
