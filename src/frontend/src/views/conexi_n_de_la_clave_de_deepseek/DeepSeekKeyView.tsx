import { useCallback, useEffect, useState, type FormEvent } from 'react';
import {
  AlertCircle,
  CheckCircle2,
  KeyRound,
  Loader2,
  RefreshCw,
  ShieldCheck,
  ShieldX,
  Trash2,
} from 'lucide-react';

import { AccessDenied } from '../acceso_perfil_de_estudio_y_administraci_n_de_cuentas/ProtectedLayout';
import {
  SECONDARY_BUTTON_CLASSES,
  INPUT_CLASSES,
  LABEL_CLASSES,
  PRIMARY_BUTTON_CLASSES,
  errorStatus,
  extractDetail,
  extractFieldErrors,
} from '../acceso_perfil_de_estudio_y_administraci_n_de_cuentas/utils';
import ConsumptionPanel from './ConsumptionPanel';
import {
  getStatus,
  registerKey,
  replaceKey,
  revokeKey,
  validateKey,
  type ConnectionState,
  type ConnectionStatus,
} from './moduleApi';

const STATUS_LABELS: Record<ConnectionState, string> = {
  activa: 'Activa',
  invalida: 'Inválida',
  pendiente_validacion: 'Pendiente de validación',
  no_configurada: 'No configurada',
};

const STATUS_BADGE_CLASSES: Record<ConnectionState, string> = {
  activa: 'bg-emerald-100 text-emerald-800 border border-emerald-200',
  invalida: 'bg-rose-100 text-rose-800 border border-rose-200',
  pendiente_validacion: 'bg-amber-100 text-amber-800 border border-amber-200',
  no_configurada: 'bg-slate-200 text-slate-700 border border-slate-300',
};

type BusyAction = 'register' | 'validate' | 'replace' | 'revoke' | null;

export default function DeepSeekKeyView() {
  const [connection, setConnection] = useState<ConnectionStatus | null>(null);
  const [loading, setLoading] = useState(true);
  const [blocked, setBlocked] = useState(false);
  const [busy, setBusy] = useState<BusyAction>(null);
  const [error, setError] = useState('');
  const [fieldError, setFieldError] = useState('');
  const [apiKey, setApiKey] = useState('');
  const [newKey, setNewKey] = useState('');
  const [actionMessage, setActionMessage] = useState('');
  const [actionTestId, setActionTestId] = useState('action-success');
  const [validationMessage, setValidationMessage] = useState('');
  const [revokeMessage, setRevokeMessage] = useState('');
  const [revokeError, setRevokeError] = useState('');

  const loadStatus = useCallback(async () => {
    setLoading(true);
    setError('');
    try {
      const result = await getStatus();
      setConnection(result);
    } catch (statusError) {
      const statusCode = errorStatus(statusError);
      if (statusCode === 401 || statusCode === 403) {
        setBlocked(true);
      } else {
        setError(
          extractDetail(statusError, 'No se pudo cargar el estado de la conexión'),
        );
      }
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadStatus();
  }, [loadStatus]);

  const handleError = (caught: unknown, fallback: string) => {
    const statusCode = errorStatus(caught);
    if (statusCode === 422) {
      const fieldErrors = extractFieldErrors(caught);
      setFieldError(fieldErrors.api_key || 'La clave es obligatoria');
      return;
    }
    setError(extractDetail(caught, fallback));
  };

  const submitRegister = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    if (busy) {
      return;
    }
    const key = apiKey.trim();
    if (!key) {
      setFieldError('La clave es obligatoria');
      return;
    }
    setBusy('register');
    setError('');
    setFieldError('');
    setActionMessage('');
    try {
      const result = await registerKey(key);
      setActionMessage(result.message);
      setActionTestId('register-success');
      setApiKey('');
      await loadStatus();
    } catch (caught) {
      handleError(caught, 'No se pudo registrar la clave');
    } finally {
      setBusy(null);
    }
  };

  const handleValidate = async () => {
    if (busy) {
      return;
    }
    setBusy('validate');
    setError('');
    setValidationMessage('');
    try {
      const result = await validateKey();
      setValidationMessage(result.message);
      await loadStatus();
    } catch (caught) {
      const statusCode = errorStatus(caught);
      if (statusCode === 404) {
        setError('No hay clave configurada');
      } else {
        setError(extractDetail(caught, 'No se pudo validar la clave'));
      }
    } finally {
      setBusy(null);
    }
  };

  const submitReplace = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    if (busy) {
      return;
    }
    const key = newKey.trim();
    if (!key) {
      setFieldError('La clave es obligatoria');
      return;
    }
    setBusy('replace');
    setError('');
    setFieldError('');
    setActionMessage('');
    try {
      const result = await replaceKey(key);
      setActionMessage(result.message);
      setActionTestId('replace-success');
      setNewKey('');
      await loadStatus();
    } catch (caught) {
      handleError(caught, 'No se pudo reemplazar la clave');
    } finally {
      setBusy(null);
    }
  };

  const handleRevoke = async () => {
    if (busy) {
      return;
    }
    setBusy('revoke');
    setRevokeError('');
    setRevokeMessage('');
    setError('');
    try {
      await revokeKey();
      setRevokeMessage('Clave revocada correctamente');
      setActionMessage('');
      setValidationMessage('');
      await loadStatus();
    } catch (caught) {
      setRevokeError(extractDetail(caught, 'No se pudo revocar la clave'));
    } finally {
      setBusy(null);
    }
  };

  if (blocked) {
    return <AccessDenied />;
  }

  if (loading && !connection) {
    return (
      <div
        data-testid="deepseek-loading"
        className="flex items-center justify-center gap-2 py-12 text-sm text-slate-500"
      >
        <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" />
        Cargando conexión con DeepSeek…
      </div>
    );
  }

  const state: ConnectionState = connection?.status ?? 'no_configurada';
  const hasKey = Boolean(connection?.configured);

  return (
    <section className="mx-auto max-w-3xl">
      <div className="mb-6 flex items-center gap-3">
        <span className="flex h-11 w-11 items-center justify-center rounded-xl bg-indigo-50 text-indigo-600">
          <KeyRound className="h-6 w-6" aria-hidden="true" />
        </span>
        <div>
          <h1 className="text-xl font-bold text-slate-900">
            Conexión de la clave de DeepSeek
          </h1>
          <p className="text-sm text-slate-500">
            Registrá, validá y controlá tu propia API key para las funciones de IA.
          </p>
        </div>
      </div>

      {actionMessage ? (
        <div
          data-testid={actionTestId}
          className="mb-4 flex items-center gap-2 rounded-lg border border-emerald-200 bg-emerald-50 px-3 py-2 text-sm text-emerald-800"
        >
          <CheckCircle2 className="h-4 w-4" aria-hidden="true" />
          <span>{actionMessage}</span>
        </div>
      ) : null}

      {revokeMessage ? (
        <div
          data-testid="revoke-success"
          className="mb-4 flex items-center gap-2 rounded-lg border border-emerald-200 bg-emerald-50 px-3 py-2 text-sm text-emerald-800"
        >
          <CheckCircle2 className="h-4 w-4" aria-hidden="true" />
          <span>{revokeMessage}</span>
        </div>
      ) : null}

      {error ? (
        <div
          data-testid="deepseek-error"
          role="alert"
          className="mb-4 flex items-start gap-2 rounded-lg border border-rose-200 bg-rose-50 px-3 py-2 text-sm text-rose-700"
        >
          <AlertCircle className="mt-0.5 h-4 w-4" aria-hidden="true" />
          <span>{error}</span>
        </div>
      ) : null}

      {revokeError ? (
        <div
          data-testid="revoke-error"
          role="alert"
          className="mb-4 flex items-start gap-2 rounded-lg border border-rose-200 bg-rose-50 px-3 py-2 text-sm text-rose-700"
        >
          <AlertCircle className="mt-0.5 h-4 w-4" aria-hidden="true" />
          <span>{revokeError}</span>
        </div>
      ) : null}

      <div
        data-testid="key-status"
        className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm"
      >
        <div className="flex flex-wrap items-center justify-between gap-3">
          <h2 className="flex items-center gap-2 text-lg font-semibold text-slate-900">
            <ShieldCheck className="h-5 w-5 text-indigo-600" aria-hidden="true" />
            Estado de la conexión
          </h2>
          <span
            className={`inline-flex items-center gap-1 rounded-full px-3 py-1 text-xs font-semibold ${STATUS_BADGE_CLASSES[state]}`}
          >
            {state === 'activa' ? (
              <ShieldCheck className="h-3.5 w-3.5" aria-hidden="true" />
            ) : state === 'invalida' ? (
              <ShieldX className="h-3.5 w-3.5" aria-hidden="true" />
            ) : null}
            {STATUS_LABELS[state]}
          </span>
        </div>

        <p className="mt-3 text-sm text-slate-600">{connection?.guidance}</p>

        {connection?.key_fingerprint ? (
          <p className="mt-2 text-sm text-slate-500">
            Clave registrada:{' '}
            <span className="font-mono text-slate-700">
              •••• {connection.key_fingerprint}
            </span>
          </p>
        ) : null}

        {validationMessage ? (
          <div
            data-testid="validation-result"
            className="mt-4 flex items-center gap-2 rounded-lg border border-indigo-200 bg-indigo-50 px-3 py-2 text-sm text-indigo-800"
          >
            <RefreshCw className="h-4 w-4" aria-hidden="true" />
            <span>{validationMessage}</span>
          </div>
        ) : null}

        {hasKey ? (
          <div className="mt-4 flex flex-wrap gap-2">
            <button
              type="button"
              onClick={() => void handleValidate()}
              disabled={busy !== null}
              className={PRIMARY_BUTTON_CLASSES}
              data-testid="validate-key-button"
            >
              {busy === 'validate' ? (
                <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" />
              ) : (
                <RefreshCw className="h-4 w-4" aria-hidden="true" />
              )}
              Validar clave
            </button>
            <button
              type="button"
              onClick={() => void handleRevoke()}
              disabled={busy !== null}
              className={SECONDARY_BUTTON_CLASSES}
              data-testid="revoke-key-button"
            >
              {busy === 'revoke' ? (
                <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" />
              ) : (
                <Trash2 className="h-4 w-4" aria-hidden="true" />
              )}
              Revocar clave
            </button>
          </div>
        ) : null}
      </div>

      {!hasKey ? (
        <form
          noValidate
          data-testid="register-key-form"
          onSubmit={submitRegister}
          className="mt-6 space-y-4 rounded-2xl border border-slate-200 bg-white p-6 shadow-sm"
        >
          <h2 className="text-lg font-semibold text-slate-900">Registrar API key</h2>
          <div>
            <label htmlFor="deepseek-api-key" className={LABEL_CLASSES}>
              API key de DeepSeek
            </label>
            <input
              id="deepseek-api-key"
              type="password"
              autoComplete="off"
              data-testid="api-key-input"
              className={INPUT_CLASSES}
              value={apiKey}
              onChange={(event) => {
                setApiKey(event.target.value);
                setFieldError('');
              }}
              disabled={busy !== null}
              placeholder="sk-..."
            />
            {fieldError ? (
              <p data-testid="api-key-error" className="mt-1 text-xs text-rose-600">
                {fieldError}
              </p>
            ) : null}
            <p className="mt-1 text-xs text-slate-500">
              La clave se almacena cifrada y solo se muestran sus últimos cuatro
              caracteres.
            </p>
          </div>
          <button
            type="submit"
            className={PRIMARY_BUTTON_CLASSES}
            disabled={busy !== null}
            data-testid="register-key-button"
          >
            {busy === 'register' ? (
              <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" />
            ) : (
              <KeyRound className="h-4 w-4" aria-hidden="true" />
            )}
            Registrar clave
          </button>
        </form>
      ) : (
        <form
          noValidate
          data-testid="replace-key-form"
          onSubmit={submitReplace}
          className="mt-6 space-y-4 rounded-2xl border border-slate-200 bg-white p-6 shadow-sm"
        >
          <h2 className="text-lg font-semibold text-slate-900">Reemplazar API key</h2>
          <div>
            <label htmlFor="deepseek-new-api-key" className={LABEL_CLASSES}>
              Nueva API key de DeepSeek
            </label>
            <input
              id="deepseek-new-api-key"
              type="password"
              autoComplete="off"
              data-testid="replace-api-key-input"
              className={INPUT_CLASSES}
              value={newKey}
              onChange={(event) => {
                setNewKey(event.target.value);
                setFieldError('');
              }}
              disabled={busy !== null}
              placeholder="sk-..."
            />
            {fieldError ? (
              <p data-testid="api-key-error" className="mt-1 text-xs text-rose-600">
                {fieldError}
              </p>
            ) : null}
          </div>
          <button
            type="submit"
            className={PRIMARY_BUTTON_CLASSES}
            disabled={busy !== null}
            data-testid="replace-key-button"
          >
            {busy === 'replace' ? (
              <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" />
            ) : (
              <RefreshCw className="h-4 w-4" aria-hidden="true" />
            )}
            Reemplazar clave
          </button>
        </form>
      )}

      <ConsumptionPanel hasKey={hasKey} />
    </section>
  );
}
