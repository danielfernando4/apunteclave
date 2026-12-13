import { useEffect, useState, type FormEvent } from 'react';
import {
  AlertCircle,
  CheckCircle2,
  Loader2,
  Save,
  ShieldAlert,
  UserRound,
} from 'lucide-react';
import { Link } from 'react-router-dom';

import type { Profile } from '@/api/types';

import { getProfile, updateProfile } from './moduleApi';
import {
  INPUT_CLASSES,
  LABEL_CLASSES,
  PRIMARY_BUTTON_CLASSES,
  extractDetail,
  extractFieldErrors,
  fieldLabel,
} from './utils';

interface ProfileFormState {
  full_name: string;
  education_level: string;
  subjects: string;
}

const EMPTY_FORM: ProfileFormState = {
  full_name: '',
  education_level: '',
  subjects: '',
};

function splitSubjects(value: string): string[] {
  return value
    .split(',')
    .map((subject) => subject.trim())
    .filter((subject) => subject.length > 0);
}

function formFromProfile(profile: Profile): ProfileFormState {
  return {
    full_name: profile.full_name,
    education_level: profile.education_level,
    subjects: profile.subjects.join(', '),
  };
}

export default function PerfilView() {
  const [form, setForm] = useState<ProfileFormState>(EMPTY_FORM);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [blocked, setBlocked] = useState(false);
  const [notFound, setNotFound] = useState(false);
  const [success, setSuccess] = useState('');
  const [error, setError] = useState('');
  const [fieldErrors, setFieldErrors] = useState<Record<string, string>>({});

  useEffect(() => {
    let active = true;
    getProfile()
      .then((profile) => {
        if (active) {
          setForm(formFromProfile(profile));
        }
      })
      .catch((profileError) => {
        if (!active) {
          return;
        }
        const statusCode = (profileError as { status?: number }).status;
        if (statusCode === 401 || statusCode === 403) {
          setBlocked(true);
        } else if (statusCode === 404) {
          setNotFound(true);
        } else {
          setError(extractDetail(profileError, 'No se pudo cargar tu perfil'));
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

  const updateField = (field: keyof ProfileFormState, value: string) => {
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
    if (saving) {
      return;
    }
    const errors: Record<string, string> = {};
    if (!form.full_name.trim()) {
      errors.full_name = 'El nombre es obligatorio';
    }
    if (!form.education_level.trim()) {
      errors.education_level = 'El nivel educativo es obligatorio';
    }
    if (splitSubjects(form.subjects).length === 0) {
      errors.subjects = 'Indicá al menos una materia de interés';
    }
    if (Object.keys(errors).length > 0) {
      setFieldErrors(errors);
      setError('Revisá los campos marcados');
      setSuccess('');
      return;
    }
    setSaving(true);
    setError('');
    setSuccess('');
    setFieldErrors({});
    try {
      const updated = await updateProfile({
        full_name: form.full_name.trim(),
        education_level: form.education_level.trim(),
        subjects: splitSubjects(form.subjects),
      });
      setForm(formFromProfile(updated));
      setSuccess('Perfil actualizado');
    } catch (saveError) {
      const statusCode = (saveError as { status?: number }).status;
      if (statusCode === 422) {
        setFieldErrors(extractFieldErrors(saveError));
        setError('Revisá los campos marcados');
      } else if (statusCode === 403) {
        setError('Tu cuenta no está habilitada para actualizar el perfil');
      } else {
        setError(extractDetail(saveError, 'No se pudo actualizar el perfil'));
      }
    } finally {
      setSaving(false);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center gap-2 py-12 text-sm text-slate-500">
        <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" />
        Cargando perfil…
      </div>
    );
  }

  if (blocked) {
    return (
      <div
        data-testid="perfil-bloqueado"
        className="mx-auto max-w-lg rounded-xl border border-rose-200 bg-white p-8 text-center shadow-sm"
      >
        <ShieldAlert className="mx-auto h-10 w-10 text-rose-500" aria-hidden="true" />
        <h2 className="mt-4 text-lg font-semibold text-slate-900">Perfil bloqueado</h2>
        <p className="mt-2 text-sm text-slate-600">
          Tu cuenta no está habilitada para acceder al perfil de estudio.
        </p>
        <Link to="/login" className="mt-4 inline-flex font-semibold text-indigo-600 underline">
          Volver a iniciar sesión
        </Link>
      </div>
    );
  }

  if (notFound) {
    return (
      <div
        data-testid="perfil-no-encontrado"
        className="mx-auto max-w-lg rounded-xl border border-amber-200 bg-white p-8 text-center shadow-sm"
      >
        <AlertCircle className="mx-auto h-10 w-10 text-amber-500" aria-hidden="true" />
        <h2 className="mt-4 text-lg font-semibold text-slate-900">
          No se encontró tu perfil de estudio
        </h2>
        <p className="mt-2 text-sm text-slate-600">
          No pudimos cargar los datos de tu perfil. Volvé a iniciar sesión para
          intentarlo de nuevo.
        </p>
        <Link to="/login" className="mt-4 inline-flex font-semibold text-indigo-600 underline">
          Volver a iniciar sesión
        </Link>
      </div>
    );
  }

  return (
    <section data-testid="perfil-form" className="mx-auto max-w-2xl">
      <div className="mb-6 flex items-center gap-3">
        <span className="flex h-11 w-11 items-center justify-center rounded-xl bg-indigo-50 text-indigo-600">
          <UserRound className="h-6 w-6" aria-hidden="true" />
        </span>
        <div>
          <h1 className="text-xl font-bold text-slate-900">Mi perfil de estudio</h1>
          <p className="text-sm text-slate-500">
            Actualizá tu nombre, nivel educativo y materias de interés.
          </p>
        </div>
      </div>

      <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
        {success ? (
          <div
            data-testid="perfil-success"
            className="mb-4 flex items-center gap-2 rounded-lg border border-emerald-200 bg-emerald-50 px-3 py-2 text-sm text-emerald-800"
          >
            <CheckCircle2 className="h-4 w-4" aria-hidden="true" />
            <span>{success}</span>
          </div>
        ) : null}

        {error ? (
          <div
            data-testid="perfil-error"
            role="alert"
            className="mb-4 flex items-start gap-2 rounded-lg border border-rose-200 bg-rose-50 px-3 py-2 text-sm text-rose-700"
          >
            <AlertCircle className="mt-0.5 h-4 w-4" aria-hidden="true" />
            <span>{error}</span>
          </div>
        ) : null}

        <form noValidate data-testid="profile-form" onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label htmlFor="perfil-name" className={LABEL_CLASSES}>
              Nombre
            </label>
            <input
              id="perfil-name"
              data-testid="perfil-name"
              className={INPUT_CLASSES}
              value={form.full_name}
              onChange={(event) => updateField('full_name', event.target.value)}
              disabled={saving}
            />
            {fieldErrors.full_name ? (
              <p data-testid="perfil-error-full_name" className="mt-1 text-xs text-rose-600">
                {fieldErrors.full_name}
              </p>
            ) : null}
          </div>

          <div>
            <label htmlFor="perfil-education-level" className={LABEL_CLASSES}>
              Nivel educativo
            </label>
            <input
              id="perfil-education-level"
              data-testid="perfil-education-level"
              className={INPUT_CLASSES}
              value={form.education_level}
              onChange={(event) => updateField('education_level', event.target.value)}
              disabled={saving}
            />
            {fieldErrors.education_level ? (
              <p
                data-testid="perfil-error-education_level"
                className="mt-1 text-xs text-rose-600"
              >
                {fieldErrors.education_level}
              </p>
            ) : null}
          </div>

          <div>
            <label htmlFor="perfil-subjects" className={LABEL_CLASSES}>
              Materias de interés
            </label>
            <input
              id="perfil-subjects"
              data-testid="perfil-subjects"
              className={INPUT_CLASSES}
              placeholder="Matemáticas, Historia"
              value={form.subjects}
              onChange={(event) => updateField('subjects', event.target.value)}
              disabled={saving}
            />
            <p className="mt-1 text-xs text-slate-500">Separá las materias con comas.</p>
            {fieldErrors.subjects ? (
              <p data-testid="perfil-error-subjects" className="mt-1 text-xs text-rose-600">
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

          <button type="submit" className={PRIMARY_BUTTON_CLASSES} disabled={saving}>
            {saving ? (
              <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" />
            ) : (
              <Save className="h-4 w-4" aria-hidden="true" />
            )}
            Guardar cambios
          </button>
        </form>
      </div>
    </section>
  );
}
