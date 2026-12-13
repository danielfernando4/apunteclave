import { cleanup, render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { MemoryRouter } from 'react-router-dom';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';

import DeepSeekKeyView from '../DeepSeekKeyView';
import * as moduleApi from '../moduleApi';
import type { ConnectionStatus } from '../moduleApi';

vi.mock('../moduleApi', () => ({
  getStatus: vi.fn(),
  registerKey: vi.fn(),
  validateKey: vi.fn(),
  replaceKey: vi.fn(),
  revokeKey: vi.fn(),
  getConsumption: vi.fn(),
}));

const api = vi.mocked(moduleApi);

function statusError(status: number): Error {
  return Object.assign(new Error(String(status)), { status });
}

function makeStatus(overrides: Partial<ConnectionStatus> = {}): ConnectionStatus {
  return {
    status: 'no_configurada',
    key_fingerprint: null,
    last_validated_at: null,
    guidance: 'Registrá tu API key de DeepSeek para habilitar las funciones de IA.',
    configured: false,
    ...overrides,
  };
}

function renderView() {
  return render(
    <MemoryRouter initialEntries={['/perfil/clave-deepseek']}>
      <DeepSeekKeyView />
    </MemoryRouter>,
  );
}

beforeEach(() => {
  api.getStatus.mockReset();
  api.registerKey.mockReset();
  api.validateKey.mockReset();
  api.replaceKey.mockReset();
  api.revokeKey.mockReset();
  api.getConsumption.mockReset();
  api.getConsumption.mockRejectedValue(statusError(404));
});

afterEach(() => {
  cleanup();
});

describe('deepseek key status and validation', () => {
  it('test_ui_req_01_register_flow', async () => {
    const user = userEvent.setup();
    api.getStatus
      .mockResolvedValueOnce(makeStatus())
      .mockResolvedValueOnce(
        makeStatus({
          status: 'pendiente_validacion',
          key_fingerprint: '1234',
          configured: true,
          guidance: 'La clave quedó pendiente de validación.',
        }),
      );
    api.registerKey.mockResolvedValue({
      status: 'pendiente_validacion',
      key_fingerprint: '1234',
      message: 'Clave registrada correctamente',
    });

    renderView();
    await screen.findByTestId('register-key-form');
    await user.type(screen.getByTestId('api-key-input'), 'sk-test-abcd1234');
    await user.click(screen.getByRole('button', { name: 'Registrar clave' }));

    expect(await screen.findByTestId('register-success')).toHaveTextContent(
      'Clave registrada correctamente',
    );
    expect(api.registerKey).toHaveBeenCalledWith('sk-test-abcd1234');
    expect(await screen.findByText('•••• 1234')).toBeInTheDocument();
  });

  it('test_ui_req_02_validate_flow', async () => {
    const user = userEvent.setup();
    api.getStatus
      .mockResolvedValueOnce(
        makeStatus({
          status: 'pendiente_validacion',
          key_fingerprint: '1234',
          configured: true,
          guidance: 'La clave quedó pendiente de validación.',
        }),
      )
      .mockResolvedValueOnce(
        makeStatus({
          status: 'activa',
          key_fingerprint: '1234',
          configured: true,
          guidance: 'Tu conexión está activa y lista para usar las funciones de IA.',
        }),
      );
    api.validateKey.mockResolvedValue({
      status: 'activa',
      message: 'La clave es válida y la conexión está activa.',
    });

    renderView();
    await user.click(await screen.findByTestId('validate-key-button'));

    expect(await screen.findByTestId('validation-result')).toHaveTextContent(
      'activa',
    );
    expect(await screen.findByTestId('key-status')).toHaveTextContent('Activa');
  });

  it('test_ui_req_03_status_panel_flow', async () => {
    api.getStatus.mockResolvedValue(
      makeStatus({
        status: 'invalida',
        key_fingerprint: '9999',
        configured: true,
        guidance:
          'La clave no fue aceptada por el proveedor. Reemplazala o validala nuevamente.',
      }),
    );

    renderView();
    const panel = await screen.findByTestId('key-status');
    expect(panel).toHaveTextContent('Inválida');
    expect(panel).toHaveTextContent('Reemplazala');
    expect(panel).toHaveTextContent('•••• 9999');
  });
});
