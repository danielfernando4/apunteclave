import { cleanup, render, screen, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { MemoryRouter } from 'react-router-dom';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';

import ConsumptionPanel from '../ConsumptionPanel';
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

describe('deepseek replace, revoke and consumption', () => {
  it('test_ui_req_04_replace_flow', async () => {
    const user = userEvent.setup();
    api.getStatus
      .mockResolvedValueOnce(
        makeStatus({
          status: 'activa',
          key_fingerprint: '1234',
          configured: true,
          guidance: 'Tu conexión está activa.',
        }),
      )
      .mockResolvedValueOnce(
        makeStatus({
          status: 'pendiente_validacion',
          key_fingerprint: '4321',
          configured: true,
          guidance: 'La clave quedó pendiente de validación.',
        }),
      );
    api.replaceKey.mockResolvedValue({
      status: 'pendiente_validacion',
      key_fingerprint: '4321',
      message: 'Clave reemplazada; valide la nueva clave',
    });

    renderView();
    await user.type(
      await screen.findByTestId('replace-api-key-input'),
      'sk-test-replaced-4321',
    );
    await user.click(screen.getByRole('button', { name: 'Reemplazar clave' }));

    expect(await screen.findByTestId('replace-success')).toHaveTextContent(
      'reemplazada',
    );
    expect(api.replaceKey).toHaveBeenCalledWith('sk-test-replaced-4321');
  });

  it('test_ui_req_05_revoke_flow', async () => {
    const user = userEvent.setup();
    api.getStatus
      .mockResolvedValueOnce(
        makeStatus({
          status: 'activa',
          key_fingerprint: '1234',
          configured: true,
          guidance: 'Tu conexión está activa.',
        }),
      )
      .mockResolvedValueOnce(makeStatus());
    api.revokeKey.mockResolvedValue(undefined);

    renderView();
    await user.click(await screen.findByTestId('revoke-key-button'));

    expect(await screen.findByTestId('revoke-success')).toHaveTextContent(
      'revocada',
    );
    expect(await screen.findByTestId('key-status')).toHaveTextContent(
      'No configurada',
    );
  });

  it('test_ui_req_06_consumption_flow', async () => {
    api.getStatus.mockResolvedValue(
      makeStatus({
        status: 'activa',
        key_fingerprint: '1234',
        configured: true,
        guidance: 'Tu conexión está activa.',
      }),
    );
    api.getConsumption.mockResolvedValue({
      tokens_used: 1500,
      cost_usd: 0.0123,
      period: '2026-05',
      key_fingerprint: '1234',
    });

    renderView();
    const table = await screen.findByTestId('consumption-table');
    expect(within(table).getByText('1500')).toBeInTheDocument();
    expect(table).toHaveTextContent('2026-05');
  });

  it('test_ui_req_06_empty_state_flow', async () => {
    api.getConsumption.mockRejectedValue(statusError(404));

    render(
      <MemoryRouter>
        <ConsumptionPanel hasKey />
      </MemoryRouter>,
    );

    const empty = await screen.findByTestId('consumption-empty');
    expect(empty).toHaveTextContent('Todavía no hay consumo');
    expect(
      within(empty).getByRole('link', { name: 'Registrar una clave' }),
    ).toHaveAttribute('href', '/perfil/clave-deepseek');
  });
});
