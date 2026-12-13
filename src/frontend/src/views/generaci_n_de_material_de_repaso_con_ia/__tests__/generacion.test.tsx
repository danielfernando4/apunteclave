import { cleanup, render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import type { ReactNode } from 'react';
import { MemoryRouter } from 'react-router-dom';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';

import { apiRequest } from '@/api/client';
import type { Note, Subject, User } from '@/api/types';

import {
  AuthContext,
  type AuthContextValue,
} from '../../acceso_perfil_de_estudio_y_administraci_n_de_cuentas/AuthContext';
import GenerarMaterialView from '../GenerarMaterialView';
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

const SUBJECT: Subject = {
  id: 1,
  owner_user_id: 2,
  name: 'Biología Celular',
  created_at: '2026-01-02T00:00:00Z',
  updated_at: '2026-01-02T00:00:00Z',
};

const NOTE: Note = {
  id: 10,
  subject_id: 1,
  owner_user_id: 2,
  title: 'La célula y sus organelos',
  content:
    'La célula es la unidad básica de la vida y contiene organelos como el núcleo y las mitocondrias.',
  note_date: '2024-05-10',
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

function payloadFor(kind: MaterialKind) {
  if (kind === 'conceptos') {
    return {
      concepts: [{ term: 'Concepto principal', definition: 'Definición breve' }],
    };
  }
  if (kind === 'cuestionario') {
    return {
      questions: [
        { question: '¿Qué es la célula?', options: ['Unidad básica', 'Otra'] },
      ],
    };
  }
  if (kind === 'tarjetas') {
    return { cards: [{ front: 'Frente de tarjeta', back: 'Reverso de tarjeta' }] };
  }
  return {
    title: 'Guía de estudio',
    sections: [{ heading: 'Contenido principal', body: 'Resumen de la guía' }],
  };
}

function makeMaterial(
  kind: MaterialKind,
  overrides: Partial<Material> = {},
): Material {
  return {
    id: 55,
    owner_user_id: 2,
    subject_id: 1,
    kind,
    status: 'en_revision',
    payload: payloadFor(kind),
    source_note_ids: [10],
    created_at: '2026-01-02T00:00:00Z',
    updated_at: '2026-01-02T00:00:00Z',
    saved_at: null,
    ...overrides,
  };
}

function httpError(status: number, detail: string): Error {
  return Object.assign(new Error(detail), { status, detail });
}

function installMock(generateError?: Error) {
  apiMock.mockImplementation(async (path: string, options?: RequestInit) => {
    const method = (options?.method || 'GET').toUpperCase();
    if (path.includes('/apuntes-disponibles') && method === 'GET') {
      return [
        {
          id: NOTE.id,
          subject_id: NOTE.subject_id,
          title: NOTE.title,
          content_length: NOTE.content.length,
        },
      ] as never;
    }
    if (path.includes('/materias/1/apuntes') && method === 'GET') {
      return [NOTE] as never;
    }
    if (path.endsWith('/materias_y_apuntes_de_estudio/materias') && method === 'GET') {
      return [SUBJECT] as never;
    }
    if (path.endsWith('/generaci_n_de_material_de_repaso_con_ia/generar')) {
      if (generateError) {
        throw generateError;
      }
      const body = JSON.parse(String(options?.body || '{}'));
      return makeMaterial(body.kind) as never;
    }
    if (path.endsWith('/generaci_n_de_material_de_repaso_con_ia/tarjetas')) {
      if (generateError) {
        throw generateError;
      }
      return makeMaterial('tarjetas') as never;
    }
    if (path.endsWith('/guardar')) {
      return makeMaterial('guia', {
        status: 'guardado',
        saved_at: '2026-01-03T00:00:00Z',
      }) as never;
    }
    if (method === 'DELETE') {
      return undefined as never;
    }
    return [] as never;
  });
}

function renderView(ui: ReactNode) {
  return render(
    <AuthContext.Provider value={buildAuth()}>
      <MemoryRouter initialEntries={['/material-repaso/generar']}>
        {ui}
      </MemoryRouter>
    </AuthContext.Provider>,
  );
}

async function prepare(user: ReturnType<typeof userEvent.setup>) {
  await screen.findByRole('option', { name: 'Biología Celular' });
  await user.selectOptions(screen.getByLabelText('Materia'), 'Biología Celular');
  await screen.findByTestId('apunte-checkbox-10');
  await user.click(screen.getByTestId('apunte-checkbox-10'));
}

beforeEach(() => {
  apiMock.mockReset();
});

afterEach(() => {
  cleanup();
});

describe('generacion de material de repaso', () => {
  it('test_ui_req_01_seleccion_flow', async () => {
    const user = userEvent.setup();
    installMock();
    renderView(<GenerarMaterialView />);

    await screen.findByRole('option', { name: 'Biología Celular' });
    await user.selectOptions(screen.getByLabelText('Materia'), 'Biología Celular');
    await screen.findByTestId('apunte-checkbox-10');

    await user.click(screen.getByRole('button', { name: 'Generar material' }));
    expect(await screen.findByTestId('aviso-sin-apuntes')).toHaveTextContent(
      'Debe seleccionar al menos un apunte',
    );

    await user.click(screen.getByTestId('apunte-checkbox-10'));
    await user.click(screen.getByRole('button', { name: 'Generar material' }));
    expect(await screen.findByTestId('material-preview')).toBeInTheDocument();
    expect(apiMock).toHaveBeenCalledWith(
      expect.stringContaining('/generar'),
      expect.objectContaining({ method: 'POST' }),
    );
  });

  it('test_ui_req_02_guia_flow', async () => {
    const user = userEvent.setup();
    installMock();
    renderView(<GenerarMaterialView />);
    await prepare(user);

    await user.click(screen.getByTestId('btn-generar-guia'));
    expect(await screen.findByTestId('material-preview')).toHaveTextContent(
      'Guía de estudio',
    );

    await user.click(screen.getByRole('button', { name: 'Guardar material' }));
    expect(await screen.findByTestId('material-guardado-ok')).toHaveTextContent(
      'El material de repaso quedó guardado',
    );
  });

  it('test_ui_req_03_conceptos_flow', async () => {
    const user = userEvent.setup();
    installMock();
    renderView(<GenerarMaterialView />);
    await prepare(user);

    await user.selectOptions(screen.getByLabelText('Tipo de material'), 'conceptos');
    await user.click(screen.getByTestId('btn-extraer-conceptos'));
    expect(await screen.findByTestId('material-preview')).toHaveTextContent(
      'Concepto principal',
    );
  });

  it('test_ui_req_04_cuestionario_flow', async () => {
    const user = userEvent.setup();
    installMock();
    renderView(<GenerarMaterialView />);
    await prepare(user);

    await user.selectOptions(
      screen.getByLabelText('Tipo de material'),
      'cuestionario',
    );
    await user.click(screen.getByTestId('btn-generar-cuestionario'));
    expect(await screen.findByTestId('material-preview')).toHaveTextContent(
      '¿Qué es la célula?',
    );
  });

  it('test_ui_req_05_generate_cards_flow', async () => {
    const user = userEvent.setup();
    installMock();
    renderView(<GenerarMaterialView />);
    await prepare(user);

    await user.selectOptions(
      screen.getByLabelText('Tipo de material'),
      'tarjetas_repaso',
    );
    await user.click(screen.getByTestId('btn-generar-tarjetas'));
    expect(await screen.findByTestId('tarjetas-preview')).toHaveTextContent(
      'Frente de tarjeta',
    );
    expect(apiMock).toHaveBeenCalledWith(
      expect.stringContaining('/tarjetas'),
      expect.objectContaining({ method: 'POST' }),
    );
  });

  it('test_ui_req_06_review_discard_flow', async () => {
    const user = userEvent.setup();
    installMock();
    renderView(<GenerarMaterialView />);
    await prepare(user);

    await user.selectOptions(
      screen.getByLabelText('Tipo de material'),
      'tarjetas_repaso',
    );
    await user.click(screen.getByTestId('btn-generar-tarjetas'));
    await screen.findByTestId('material-preview');

    await user.click(screen.getByRole('button', { name: 'Descartar material' }));
    expect(await screen.findByTestId('material-descartado-ok')).toHaveTextContent(
      'El material generado fue descartado',
    );
  });

  it('test_ui_req_09_aviso_sin_clave', async () => {
    const user = userEvent.setup();
    installMock(
      httpError(
        409,
        'No hay una clave de DeepSeek configurada. Regístrala en tu perfil.',
      ),
    );
    renderView(<GenerarMaterialView />);
    await prepare(user);

    await user.click(screen.getByRole('button', { name: 'Generar material' }));
    expect(await screen.findByTestId('aviso-generacion')).toBeInTheDocument();
    expect(
      await screen.findByTestId('aviso-clave-no-configurada'),
    ).toHaveTextContent('No hay una clave de DeepSeek configurada');
    expect(
      screen.getByRole('link', { name: 'Configurar mi clave de DeepSeek' }),
    ).toHaveAttribute('href', '/perfil/clave-deepseek');
  });

  it('test_ui_req_09_aviso_clave_invalida', async () => {
    const user = userEvent.setup();
    installMock(
      httpError(
        422,
        'La clave de DeepSeek no es aceptada por el proveedor. Reemplázala o valídala nuevamente.',
      ),
    );
    renderView(<GenerarMaterialView />);
    await prepare(user);

    await user.click(screen.getByRole('button', { name: 'Generar material' }));
    expect(await screen.findByTestId('aviso-clave-invalida')).toHaveTextContent(
      'no es aceptada',
    );
  });

  it('test_ui_req_09_aviso_fallo_proveedor', async () => {
    const user = userEvent.setup();
    installMock(
      httpError(502, 'No se pudo completar la generación. Reintenta más tarde.'),
    );
    renderView(<GenerarMaterialView />);
    await prepare(user);

    await user.click(screen.getByRole('button', { name: 'Generar material' }));
    expect(await screen.findByTestId('aviso-fallo-proveedor')).toHaveTextContent(
      'Reintenta',
    );
  });

  it('test_ui_req_09_aviso_texto_insuficiente', async () => {
    const user = userEvent.setup();
    installMock(
      httpError(
        422,
        'El contenido de los apuntes es insuficiente. Selecciona apuntes con más contenido.',
      ),
    );
    renderView(<GenerarMaterialView />);
    await prepare(user);

    await user.click(screen.getByRole('button', { name: 'Generar material' }));
    expect(await screen.findByTestId('aviso-texto-insuficiente')).toHaveTextContent(
      'insuficiente',
    );
  });

  it('test_ui_req_11_confirmacion_sin_clave', async () => {
    const user = userEvent.setup();
    installMock();
    renderView(<GenerarMaterialView />);
    await prepare(user);

    await user.click(screen.getByRole('button', { name: 'Generar material' }));
    const confirmation = await screen.findByTestId('confirmacion-generacion');
    expect(confirmation.textContent ?? '').not.toContain('sk-');
  });

  it('test_ui_req_11_material_sin_clave', async () => {
    const user = userEvent.setup();
    installMock();
    renderView(<GenerarMaterialView />);
    await prepare(user);

    await user.click(screen.getByRole('button', { name: 'Generar material' }));
    const material = await screen.findByTestId('material-contenido');
    expect(material.textContent ?? '').not.toContain('sk-');
  });

  it('test_ui_req_11_aviso_sin_clave', async () => {
    const user = userEvent.setup();
    installMock(
      httpError(
        422,
        'La clave de DeepSeek no es aceptada por el proveedor. Reemplázala o valídala nuevamente.',
      ),
    );
    renderView(<GenerarMaterialView />);
    await prepare(user);

    await user.click(screen.getByRole('button', { name: 'Generar material' }));
    const aviso = await screen.findByTestId('aviso-generacion');
    expect(aviso.textContent ?? '').not.toContain('sk-');
  });
});
