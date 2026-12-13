import { useEffect, useState, type FormEvent } from 'react';
import { AlertCircle, CheckCircle2, Loader2, ShieldCheck } from 'lucide-react';
import { Link, useNavigate } from 'react-router-dom';

import { setAuthToken } from '@/api/client';
import type { SetupStatus } from '@/api/types';

import { useAuth } from './AuthContext';
import { getSetupStatus, runSetup } from './moduleApi';
import {
  INPUT_CLASSES,
  LABEL_CLASSES,
  PRIMARY_BUTTON_CLASSES,
  extractDetail,
  extractFieldErrors,
  fieldLabel,
} from './utils';

interface SetupFormState {
  full_name: string;
  email: string;
  password: string;
  password_confirm: string;
}

const EMPTY_FORM: SetupFormState = {
  full_name: '',
  email: '',
  password: '',
  password_confirm: '',
};

export default function SetupView() {
  const { setUser } = useAuth();
  const navigate = useNavigate();
  const [status, setStatus] = useState<SetupStatus | null>(null);
  const [loading, setLoading] = useState(true);
  const [form, setForm] = useState<SetupFormState>(EMPTY_FORM);
  const [fieldErrors, setFieldErrors] = useState<Record<string, string>>({});
  const [generalError, setGeneralError] = useState('');
  const [submitting, setSubmitting] = useState(false);

  useEffect(() => {
    let active = true;
    getSetupStatus()
      .then((result) => {
        if (active) {
          setStatus(result);
        }
      })
      .catch((error) => {
        if (active) {
          setGeneralError(
            extractDetail(error, 'No se pudo consultar la configuración inicial'),
          );
        }
      })
      .finally(() => {
        if (active) {
          setLoading(false);
        }
      });
    return () => {
      active = false;
    };
  }, []);

  const updateField = (field: keyof SetupFormState, value: string) => {
    setForm((previous) => ({ ...previous, [field]: value }));
    setFieldErrors((previous) => {
      if (!previous[field]) {
        return previous;
      }
      const next = { ...previous };
      delete next[field];
      return next;
    });
  };

  const validate = (): Record<string, string> => {
    const errors: Record<string, string> = {};
    if (!form.full_name.trim()) {
      errors.full_name = 'El nombre es obligatorio';
    }
    if (!form.email.trim()) {
      errors.email = 'El correo electrónico es obligatorio';
    }
    if (!form.password) {
      errors.password = 'La contraseña es obligatoria';
    } else if (form.password.length < 8) {
      errors.password = 'La contraseña debe tener al menos 8 caracteres';
    }
    if (!form.password_confirm) {
      errors.password_confirm = 'Confirmá la contraseña';
    } else if (form.password_confirm !== form.password) {
      errors.password_confirm = 'Las contraseñas no coinciden';
    }
    return errors;
  };

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    if (submitting) {
      return;
    }
    const errors = validate();
    if (Object.keys(errors).length > 0) {
      setFieldErrors(errors);
      setGeneralError('Revisá los campos marcados');
      return;
    }
    setFieldErrors({});
    setGeneralError('');
    setSubmitting(true);
    try {
      const response = await runSetup({
        full_name: form.full_name.trim(),
        email: form.email.trim().toLowerCase(),
        password: form.password,
        password_confirm: form.password_confirm,
      });
      setAuthToken(response.access_token);
      setUser(response.user);
      navigate('/admin/cuentas');
    } catch (error) {
      const statusCode = (error as { status?: number }).status;
      if (statusCode === 422) {
        setFieldErrors(extractFieldErrors(error));
        setGeneralError('Revisá los campos marcados');
      } else if (statusCode === 409) {
        setGeneralError('La configuración inicial ya fue completada');
      } else {
        setGeneralError(
          extractDetail(error, 'No se pudo crear el administrador principal'),
        );
      }
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="flex min-h-screen items-center justify-center bg-slate-50 px-4 py-12">
      <div className="w-full max-w-lg rounded-2xl border border-slate-200 bg-white p-8 shadow-sm">
        <div className="mb-6 flex items-center gap-3">
          <span className="flex h-11 w-11 items-center justify-center rounded-xl bg-indigo-50 text-indigo-600">
            <ShieldCheck className="h-6 w-6" aria-hidden="true" />
          </span>
          <div>
            <h1 className="text-xl font-bold text-slate-900">Configuración inicial</h1>
            <p className="text-sm text-slate-500">
              Creá la cuenta del administrador principal para habilitar ApunteClave.
            </p>
          </div>
        </div>

        {loading ? (
          <div className="flex items-center justify-center gap-2 py-10 text-sm text-slate-500">
            <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" />
            Verificando estado…
          </div>
        ) : status?.completed ? (
          <div
            data-testid="setup-completed"
            className="rounded-xl border border-emerald-200 bg-emerald-50 p-5 text-sm text-emerald-800"
          >
            <div className="flex items-start gap-2">
              <CheckCircle2 className="mt-0.5 h-5 w-5" aria-hidden="true" />
              <div>
                <p className="font-semibold">La configuración inicial ya fue completada</p>
                <p className="mt-1">
                  Ya existe un administrador principal. Ingresá con tu cuenta para continuar.
                </p>
                <Link
                  to="/login"
                  className="mt-3 inline-flex font-semibold text-emerald-700 underline"
                >
                  Ir a iniciar sesión
                </Link>
              </div>
            </div>
          </div>
        ) : (
          <form noValidate data-testid="setup-form" onSubmit={handleSubmit} className="space-y-4">
            {generalError ? (
              <div
                data-testid="setup-error"
                role="alert"
                className="flex items-start gap-2 rounded-lg border border-rose-200 bg-rose-50 px-3 py-2 text-sm text-rose-700"
              >
                <AlertCircle className="mt-0.5 h-4 w-4" aria-hidden="true" />
                <span>{generalError}</span>
              </div>
            ) : null}

            <div>
              <label htmlFor="setup-full-name" className={LABEL_CLASSES}>
                Nombre completo
              </label>
              <input
                id="setup-full-name"
                data-testid="setup-name"
                className={INPUT_CLASSES}
                value={form.full_name}
                onChange={(event) => updateField('full_name', event.target.value)}
                disabled={submitting}
                autoComplete="name"
              />
              {fieldErrors.full_name ? (
                <p data-testid="setup-error-full_name" className="mt-1 text-xs text-rose-600">
                  {fieldErrors.full_name}
                </p>
              ) : null}
            </div>

            <div>
              <label htmlFor="setup-email" className={LABEL_CLASSES}>
                Correo electrónico
              </label>
              <input
                id="setup-email"
                data-testid="setup-email"
                type="email"
                className={INPUT_CLASSES}
                value={form.email}
                onChange={(event) => updateField('email', event.target.value)}
                disabled={submitting}
                autoComplete="email"
              />
              {fieldErrors.email ? (
                <p data-testid="setup-error-email" className="mt-1 text-xs text-rose-600">
                  {fieldErrors.email}
                </p>
              ) : null}
            </div>

            <div>
              <label htmlFor="setup-password" className={LABEL_CLASSES}>
                Contraseña
              </label>
              <input
                id="setup-password"
                data-testid="setup-password"
                type="password"
                className={INPUT_CLASSES}
                value={form.password}
                onChange={(event) => updateField('password', event.target.value)}
                disabled={submitting}
                autoComplete="new-password"
              />
              {fieldErrors.password ? (
                <p data-testid="setup-error-password" className="mt-1 text-xs text-rose-600">
                  {fieldErrors.password}
                </p>
              ) : null}
            </div>

            <div>
              <label htmlFor="setup-password-confirm" className={LABEL_CLASSES}>
                Confirmar contraseña
              </label>
              <input
                id="setup-password-confirm"
                data-testid="setup-password-confirm"
                type="password"
                className={INPUT_CLASSES}
                value={form.password_confirm}
                onChange={(event) => updateField('password_confirm', event.target.value)}
                disabled={submitting}
                autoComplete="new-password"
              />
              {fieldErrors.password_confirm ? (
                <p
                  data-testid="setup-error-password_confirm"
                  className="mt-1 text-xs text-rose-600"
                >
                  {fieldErrors.password_confirm}
                </p>
              ) : null}
            </div>

            {Object.keys(fieldErrors).length > 0 ? (
              <ul className="list-disc space-y-1 rounded-lg bg-rose-50 px-5 py-3 text-xs text-rose-700">
                {Object.entries(fieldErrors).map(([field, message]) => (
                  <li key={field}>
                    {fieldLabel(field)}: {message}
                  </li>
                ))}
              </ul>
            ) : null}

            <button
              type="submit"
              className={`${PRIMARY_BUTTON_CLASSES} w-full`}
              disabled={submitting}
            >
              {submitting ? (
                <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" />
              ) : (
                <ShieldCheck className="h-4 w-4" aria-hidden="true" />
              )}
              Crear administrador
            </button>
          </form>
        )}

        <p className="mt-6 text-center text-xs text-slate-500">
          ¿Ya tenés una cuenta?{' '}
          <Link to="/login" className="font-semibold text-indigo-600 hover:underline">
            Iniciar sesión
          </Link>
        </p>
      </div>
    </div>
  );
}
