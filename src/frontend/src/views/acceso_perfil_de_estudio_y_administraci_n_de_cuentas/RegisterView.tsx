import { useState, type FormEvent } from 'react';
import { AlertCircle, CheckCircle2, Loader2, UserPlus } from 'lucide-react';
import { Link } from 'react-router-dom';

import { registerAccount } from './moduleApi';
import {
  INPUT_CLASSES,
  LABEL_CLASSES,
  PRIMARY_BUTTON_CLASSES,
  extractDetail,
  extractFieldErrors,
  fieldLabel,
} from './utils';

interface RegisterFormState {
  full_name: string;
  email: string;
  password: string;
  password_confirm: string;
  education_level: string;
  subjects: string;
}

const EMPTY_FORM: RegisterFormState = {
  full_name: '',
  email: '',
  password: '',
  password_confirm: '',
  education_level: '',
  subjects: '',
};

function splitSubjects(value: string): string[] {
  return value
    .split(',')
    .map((subject) => subject.trim())
    .filter((subject) => subject.length > 0);
}

export default function RegisterView() {
  const [form, setForm] = useState<RegisterFormState>(EMPTY_FORM);
  const [fieldErrors, setFieldErrors] = useState<Record<string, string>>({});
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');
  const [submitting, setSubmitting] = useState(false);

  const updateField = (field: keyof RegisterFormState, value: string) => {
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
    if (!form.education_level.trim()) {
      errors.education_level = 'El nivel educativo es obligatorio';
    }
    if (splitSubjects(form.subjects).length === 0) {
      errors.subjects = 'Indicá al menos una materia de interés';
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
      setError('Revisá los campos marcados');
      setSuccess('');
      return;
    }
    setFieldErrors({});
    setError('');
    setSuccess('');
    setSubmitting(true);
    try {
      await registerAccount({
        full_name: form.full_name.trim(),
        email: form.email.trim().toLowerCase(),
        password: form.password,
        password_confirm: form.password_confirm,
        education_level: form.education_level.trim(),
        subjects: splitSubjects(form.subjects),
      });
      setSuccess('Solicitud recibida, pendiente de aprobación');
    } catch (registerError) {
      const statusCode = (registerError as { status?: number }).status;
      if (statusCode === 422) {
        setFieldErrors(extractFieldErrors(registerError));
        setError('Revisá los campos marcados');
      } else if (statusCode === 409) {
        const detail = extractDetail(registerError, 'El identificador ya está en uso');
        setError(
          detail.toLowerCase().includes('identificador')
            ? 'El identificador ya está en uso'
            : detail,
        );
      } else {
        setError(extractDetail(registerError, 'No se pudo enviar la solicitud'));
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
            <UserPlus className="h-6 w-6" aria-hidden="true" />
          </span>
          <div>
            <h1 className="text-xl font-bold text-slate-900">Solicitar cuenta de estudiante</h1>
            <p className="text-sm text-slate-500">
              Completá tus datos. Un administrador revisará tu solicitud.
            </p>
          </div>
        </div>

        {success ? (
          <div
            data-testid="register-success"
            className="mb-4 flex items-start gap-2 rounded-lg border border-emerald-200 bg-emerald-50 px-3 py-2 text-sm text-emerald-800"
          >
            <CheckCircle2 className="mt-0.5 h-4 w-4" aria-hidden="true" />
            <span>{success}</span>
          </div>
        ) : null}

        {error ? (
          <div
            data-testid="register-error"
            role="alert"
            className="mb-4 flex items-start gap-2 rounded-lg border border-rose-200 bg-rose-50 px-3 py-2 text-sm text-rose-700"
          >
            <AlertCircle className="mt-0.5 h-4 w-4" aria-hidden="true" />
            <span>{error}</span>
          </div>
        ) : null}

        <form noValidate data-testid="register-form" onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label htmlFor="register-full-name" className={LABEL_CLASSES}>
              Nombre completo
            </label>
            <input
              id="register-full-name"
              data-testid="register-name"
              className={INPUT_CLASSES}
              value={form.full_name}
              onChange={(event) => updateField('full_name', event.target.value)}
              disabled={submitting}
              autoComplete="name"
            />
            {fieldErrors.full_name ? (
              <p data-testid="register-error-full_name" className="mt-1 text-xs text-rose-600">
                {fieldErrors.full_name}
              </p>
            ) : null}
          </div>

          <div>
            <label htmlFor="register-email" className={LABEL_CLASSES}>
              Correo electrónico
            </label>
            <input
              id="register-email"
              data-testid="register-email"
              type="email"
              className={INPUT_CLASSES}
              value={form.email}
              onChange={(event) => updateField('email', event.target.value)}
              disabled={submitting}
              autoComplete="email"
            />
            {fieldErrors.email ? (
              <p data-testid="register-error-email" className="mt-1 text-xs text-rose-600">
                {fieldErrors.email}
              </p>
            ) : null}
          </div>

          <div className="grid gap-4 sm:grid-cols-2">
            <div>
              <label htmlFor="register-password" className={LABEL_CLASSES}>
                Contraseña
              </label>
              <input
                id="register-password"
                data-testid="register-password"
                type="password"
                className={INPUT_CLASSES}
                value={form.password}
                onChange={(event) => updateField('password', event.target.value)}
                disabled={submitting}
                autoComplete="new-password"
              />
              {fieldErrors.password ? (
                <p
                  data-testid="register-error-password"
                  className="mt-1 text-xs text-rose-600"
                >
                  {fieldErrors.password}
                </p>
              ) : null}
            </div>
            <div>
              <label htmlFor="register-password-confirm" className={LABEL_CLASSES}>
                Confirmar contraseña
              </label>
              <input
                id="register-password-confirm"
                data-testid="register-password-confirm"
                type="password"
                className={INPUT_CLASSES}
                value={form.password_confirm}
                onChange={(event) => updateField('password_confirm', event.target.value)}
                disabled={submitting}
                autoComplete="new-password"
              />
              {fieldErrors.password_confirm ? (
                <p
                  data-testid="register-error-password_confirm"
                  className="mt-1 text-xs text-rose-600"
                >
                  {fieldErrors.password_confirm}
                </p>
              ) : null}
            </div>
          </div>

          <div>
            <label htmlFor="register-education-level" className={LABEL_CLASSES}>
              Nivel educativo
            </label>
            <input
              id="register-education-level"
              data-testid="register-education-level"
              className={INPUT_CLASSES}
              value={form.education_level}
              onChange={(event) => updateField('education_level', event.target.value)}
              disabled={submitting}
            />
            {fieldErrors.education_level ? (
              <p
                data-testid="register-error-education_level"
                className="mt-1 text-xs text-rose-600"
              >
                {fieldErrors.education_level}
              </p>
            ) : null}
          </div>

          <div>
            <label htmlFor="register-subjects" className={LABEL_CLASSES}>
              Materias de interés
            </label>
            <input
              id="register-subjects"
              data-testid="register-subjects"
              className={INPUT_CLASSES}
              placeholder="Matemáticas, Historia"
              value={form.subjects}
              onChange={(event) => updateField('subjects', event.target.value)}
              disabled={submitting}
            />
            <p className="mt-1 text-xs text-slate-500">Separá las materias con comas.</p>
            {fieldErrors.subjects ? (
              <p data-testid="register-error-subjects" className="mt-1 text-xs text-rose-600">
                {fieldErrors.subjects}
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
              <UserPlus className="h-4 w-4" aria-hidden="true" />
            )}
            Solicitar acceso
          </button>
        </form>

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
