import { useState, type FormEvent } from 'react';
import { AlertCircle, CheckCircle2, Loader2, LogIn } from 'lucide-react';
import { Link, useLocation, useNavigate } from 'react-router-dom';

import { setAuthToken } from '@/api/client';

import { useAuth } from './AuthContext';
import { loginUser } from './moduleApi';
import {
  INPUT_CLASSES,
  LABEL_CLASSES,
  PRIMARY_BUTTON_CLASSES,
  extractDetail,
  extractFieldErrors,
  fieldLabel,
} from './utils';

interface LoginFormState {
  email: string;
  password: string;
}

const EMPTY_FORM: LoginFormState = { email: '', password: '' };

export default function LoginView() {
  const { setUser } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const flashMessage = (location.state as { message?: string } | null)?.message;
  const [form, setForm] = useState<LoginFormState>(EMPTY_FORM);
  const [fieldErrors, setFieldErrors] = useState<Record<string, string>>({});
  const [error, setError] = useState('');
  const [submitting, setSubmitting] = useState(false);

  const updateField = (field: keyof LoginFormState, value: string) => {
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

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    if (submitting) {
      return;
    }
    const errors: Record<string, string> = {};
    if (!form.email.trim()) {
      errors.email = 'El correo electrónico es obligatorio';
    }
    if (!form.password) {
      errors.password = 'La contraseña es obligatoria';
    }
    if (Object.keys(errors).length > 0) {
      setFieldErrors(errors);
      setError('Revisá los campos marcados');
      return;
    }
    setFieldErrors({});
    setError('');
    setSubmitting(true);
    try {
      const response = await loginUser({
        email: form.email.trim().toLowerCase(),
        password: form.password,
      });
      setAuthToken(response.access_token);
      setUser(response.user);
      if (response.user.role === 'admin') {
        navigate('/admin/cuentas');
      } else {
        navigate('/perfil');
      }
    } catch (loginError) {
      const statusCode = (loginError as { status?: number }).status;
      if (statusCode === 401) {
        setError('Credenciales no válidas');
      } else if (statusCode === 403) {
        const detail = extractDetail(loginError, 'Tu cuenta no está habilitada');
        if (detail.toLowerCase().includes('pendiente')) {
          setError('Tu cuenta está pendiente de aprobación');
        } else {
          setError('Tu cuenta no está habilitada');
        }
      } else if (statusCode === 409) {
        setError('La configuración inicial no está completada');
      } else if (statusCode === 422) {
        setFieldErrors(extractFieldErrors(loginError));
        setError('Revisá los campos marcados');
      } else {
        setError(extractDetail(loginError, 'No se pudo iniciar sesión'));
      }
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="flex min-h-screen items-center justify-center bg-slate-50 px-4 py-12">
      <div className="w-full max-w-md rounded-2xl border border-slate-200 bg-white p-8 shadow-sm">
        <div className="mb-6 text-center">
          <span className="mx-auto flex h-12 w-12 items-center justify-center rounded-xl bg-indigo-50 text-indigo-600">
            <LogIn className="h-6 w-6" aria-hidden="true" />
          </span>
          <h1 className="mt-3 text-xl font-bold text-slate-900">Iniciar sesión</h1>
          <p className="mt-1 text-sm text-slate-500">
            Accedé a tu espacio personal de estudio en ApunteClave.
          </p>
        </div>

        {flashMessage ? (
          <div
            data-testid="login-flash"
            className="mb-4 flex items-center gap-2 rounded-lg border border-emerald-200 bg-emerald-50 px-3 py-2 text-sm text-emerald-800"
          >
            <CheckCircle2 className="h-4 w-4" aria-hidden="true" />
            <span>{flashMessage}</span>
          </div>
        ) : null}

        {error ? (
          <div
            data-testid="login-error"
            role="alert"
            className="mb-4 flex items-start gap-2 rounded-lg border border-rose-200 bg-rose-50 px-3 py-2 text-sm text-rose-700"
          >
            <AlertCircle className="mt-0.5 h-4 w-4" aria-hidden="true" />
            <span>{error}</span>
          </div>
        ) : null}

        <form noValidate data-testid="login-form" onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label htmlFor="login-email" className={LABEL_CLASSES}>
              Correo electrónico
            </label>
            <input
              id="login-email"
              data-testid="login-email"
              type="email"
              className={INPUT_CLASSES}
              value={form.email}
              onChange={(event) => updateField('email', event.target.value)}
              disabled={submitting}
              autoComplete="email"
            />
            {fieldErrors.email ? (
              <p data-testid="login-error-email" className="mt-1 text-xs text-rose-600">
                {fieldErrors.email}
              </p>
            ) : null}
          </div>

          <div>
            <label htmlFor="login-password" className={LABEL_CLASSES}>
              Contraseña
            </label>
            <input
              id="login-password"
              data-testid="login-password"
              type="password"
              className={INPUT_CLASSES}
              value={form.password}
              onChange={(event) => updateField('password', event.target.value)}
              disabled={submitting}
              autoComplete="current-password"
            />
            {fieldErrors.password ? (
              <p data-testid="login-error-password" className="mt-1 text-xs text-rose-600">
                {fieldErrors.password}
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
              <LogIn className="h-4 w-4" aria-hidden="true" />
            )}
            Iniciar sesión
          </button>
        </form>

        <div className="mt-6 space-y-2 text-center text-xs text-slate-500">
          <p>
            ¿No tenés cuenta?{' '}
            <Link to="/registro" className="font-semibold text-indigo-600 hover:underline">
              Registrarme
            </Link>
          </p>
          <p>
            ¿Primer arranque?{' '}
            <Link to="/setup" className="font-semibold text-indigo-600 hover:underline">
              Configurar administrador
            </Link>
          </p>
        </div>
      </div>
    </div>
  );
}
