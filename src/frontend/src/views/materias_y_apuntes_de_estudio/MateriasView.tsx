import { useCallback, useEffect, useState } from 'react';
import { BookOpen, Loader2, Pencil, Plus, Trash2, AlertTriangle } from 'lucide-react';
import { Link } from 'react-router-dom';

import type { Subject } from '@/api/types';

import { useAuth } from '../acceso_perfil_de_estudio_y_administraci_n_de_cuentas/AuthContext';
import { AccessDenied } from '../acceso_perfil_de_estudio_y_administraci_n_de_cuentas/ProtectedLayout';
import {
  INPUT_CLASSES,
  LABEL_CLASSES,
  PRIMARY_BUTTON_CLASSES,
  SECONDARY_BUTTON_CLASSES,
  errorStatus,
  extractDetail,
} from '../acceso_perfil_de_estudio_y_administraci_n_de_cuentas/utils';
import {
  countSubjectNotes,
  createSubject,
  deleteSubject,
  listSubjects,
  renameSubject,
} from './moduleApi';

interface PendingDelete {
  subject: Subject;
  count: number;
  warning: string | null;
}

export default function MateriasView() {
  const { user } = useAuth();
  const approved = user?.status === 'approved';
  const [subjects, setSubjects] = useState<Subject[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [showCreate, setShowCreate] = useState(false);
  const [createName, setCreateName] = useState('');
  const [editingId, setEditingId] = useState<number | null>(null);
  const [renameName, setRenameName] = useState('');
  const [pendingDelete, setPendingDelete] = useState<PendingDelete | null>(null);
  const [saving, setSaving] = useState(false);
  const [deleting, setDeleting] = useState(false);

  const loadSubjects = useCallback(async () => {
    setLoading(true);
    setError('');
    try {
      const data = await listSubjects();
      setSubjects(data);
    } catch (loadError) {
      setError(extractDetail(loadError, 'No se pudieron cargar tus materias'));
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    if (!approved) {
      setLoading(false);
      return;
    }
    void loadSubjects();
  }, [approved, loadSubjects]);

  const handleCreate = async (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    setError('');
    if (!createName.trim()) {
      setError('El nombre de la materia es obligatorio');
      return;
    }
    setSaving(true);
    try {
      const created = await createSubject(createName.trim());
      setSubjects((current) => [...current, created]);
      setCreateName('');
      setShowCreate(false);
    } catch (createError) {
      setError(extractDetail(createError, 'No se pudo crear la materia'));
    } finally {
      setSaving(false);
    }
  };

  const startRename = (subject: Subject) => {
    setShowCreate(false);
    setError('');
    setEditingId(subject.id);
    setRenameName(subject.name);
  };

  const handleRename = async (event: React.FormEvent<HTMLFormElement>, subject: Subject) => {
    event.preventDefault();
    setError('');
    if (!renameName.trim()) {
      setError('El nombre de la materia es obligatorio');
      return;
    }
    setSaving(true);
    try {
      const updated = await renameSubject(subject.id, renameName.trim());
      setSubjects((current) =>
        current.map((item) => (item.id === updated.id ? updated : item)),
      );
      setEditingId(null);
      setRenameName('');
    } catch (renameError) {
      setError(extractDetail(renameError, 'No se pudo renombrar la materia'));
    } finally {
      setSaving(false);
    }
  };

  const openDelete = async (subject: Subject) => {
    setError('');
    setEditingId(null);
    setShowCreate(false);
    setPendingDelete(null);
    try {
      const result = await countSubjectNotes(subject.id);
      setPendingDelete({
        subject,
        count: result.count,
        warning: result.warning ?? null,
      });
    } catch (countError) {
      const code = errorStatus(countError);
      if (code === 403) {
        setError('No tienes acceso a esta materia');
      } else if (code === 404) {
        setError('La materia no fue encontrada');
      } else {
        setError(
          extractDetail(countError, 'No se pudo verificar los apuntes de la materia'),
        );
      }
    }
  };

  const confirmDelete = async () => {
    if (!pendingDelete) {
      return;
    }
    setDeleting(true);
    setError('');
    try {
      await deleteSubject(pendingDelete.subject.id);
      setSubjects((current) =>
        current.filter((item) => item.id !== pendingDelete.subject.id),
      );
      setPendingDelete(null);
    } catch (deleteError) {
      setError(extractDetail(deleteError, 'No se pudo eliminar la materia'));
    } finally {
      setDeleting(false);
    }
  };

  if (!approved) {
    return <AccessDenied />;
  }

  return (
    <section className="mx-auto max-w-5xl">
      <div className="mb-6 flex flex-wrap items-start justify-between gap-4">
        <div className="flex items-start gap-3">
          <span className="flex h-11 w-11 items-center justify-center rounded-xl bg-indigo-50 text-indigo-600">
            <BookOpen className="h-6 w-6" aria-hidden="true" />
          </span>
          <div>
            <h1 data-testid="materias-title" className="text-xl font-bold text-slate-900">
              Mis materias
            </h1>
            <p className="text-sm text-slate-500">
              Agrupa tus apuntes por asignatura dentro de tu espacio personal.
            </p>
          </div>
        </div>
        <div className="flex flex-wrap gap-2">
          <Link to="/apuntes/buscar" className={SECONDARY_BUTTON_CLASSES}>
            Buscar apuntes
          </Link>
          <button
            type="button"
            onClick={() => {
              setShowCreate(true);
              setEditingId(null);
              setError('');
            }}
            className={PRIMARY_BUTTON_CLASSES}
            data-testid="btn-nueva-materia"
          >
            <Plus className="h-4 w-4" aria-hidden="true" />
            Nueva materia
          </button>
        </div>
      </div>

      {error ? (
        <div
          data-testid="materia-error"
          role="alert"
          className="mb-4 flex items-start gap-2 rounded-lg border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-700"
        >
          <AlertTriangle className="mt-0.5 h-4 w-4" aria-hidden="true" />
          <span>{error}</span>
        </div>
      ) : null}

      {showCreate ? (
        <form
          noValidate
          onSubmit={handleCreate}
          data-testid="form-nueva-materia"
          className="mb-6 rounded-2xl border border-slate-200 bg-white p-5 shadow-sm"
        >
          <h2 className="mb-3 text-sm font-semibold uppercase tracking-wide text-slate-500">
            Nueva materia
          </h2>
          <label htmlFor="materia-nombre" className={LABEL_CLASSES}>
            Nombre de la materia
          </label>
          <input
            id="materia-nombre"
            value={createName}
            onChange={(event) => setCreateName(event.target.value)}
            className={INPUT_CLASSES}
            placeholder="Ej. Matemáticas"
            autoComplete="off"
          />
          <div className="mt-4 flex flex-wrap gap-2">
            <button
              type="submit"
              id="btn-crear-materia"
              className={PRIMARY_BUTTON_CLASSES}
              disabled={saving}
            >
              {saving ? 'Guardando…' : 'Guardar materia'}
            </button>
            <button
              type="button"
              className={SECONDARY_BUTTON_CLASSES}
              onClick={() => {
                setShowCreate(false);
                setCreateName('');
              }}
              disabled={saving}
            >
              Cancelar
            </button>
          </div>
        </form>
      ) : null}

      {loading ? (
        <div className="flex items-center justify-center gap-2 py-12 text-sm text-slate-500">
          <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" />
          Cargando materias…
        </div>
      ) : (
        <ul
          data-testid="materias-list"
          className="divide-y divide-slate-200 rounded-2xl border border-slate-200 bg-white shadow-sm"
        >
          {subjects.length === 0 ? (
            <li className="px-4 py-10 text-center text-sm text-slate-500">
              Todavía no tienes materias. Crea la primera para empezar.
            </li>
          ) : (
            subjects.map((subject) => (
              <li
                key={subject.id}
                data-testid={`materia-item-${subject.id}`}
                className="flex flex-col gap-3 px-4 py-4 sm:flex-row sm:items-center sm:justify-between"
              >
                {editingId === subject.id ? (
                  <form
                    noValidate
                    onSubmit={(event) => handleRename(event, subject)}
                    className="flex w-full flex-col gap-2 sm:flex-row sm:items-end"
                  >
                    <div className="flex-1">
                      <label
                        htmlFor={`materia-renombrar-${subject.id}`}
                        className={LABEL_CLASSES}
                      >
                        Nombre de la materia
                      </label>
                      <input
                        id={`materia-renombrar-${subject.id}`}
                        value={renameName}
                        onChange={(event) => setRenameName(event.target.value)}
                        className={INPUT_CLASSES}
                        autoComplete="off"
                      />
                    </div>
                    <div className="flex gap-2">
                      <button
                        type="submit"
                        className={PRIMARY_BUTTON_CLASSES}
                        disabled={saving}
                      >
                        {saving ? 'Guardando…' : 'Guardar cambios'}
                      </button>
                      <button
                        type="button"
                        className={SECONDARY_BUTTON_CLASSES}
                        onClick={() => {
                          setEditingId(null);
                          setRenameName('');
                        }}
                        disabled={saving}
                      >
                        Cancelar
                      </button>
                    </div>
                  </form>
                ) : (
                  <>
                    <Link
                      to={`/materias/${subject.id}/apuntes`}
                      className="text-base font-semibold text-indigo-700 hover:underline"
                    >
                      {subject.name}
                    </Link>
                    <div className="flex flex-wrap gap-2">
                      <button
                        type="button"
                        onClick={() => startRename(subject)}
                        className={SECONDARY_BUTTON_CLASSES}
                        data-testid="btn-renombrar-materia"
                      >
                        <Pencil className="h-4 w-4" aria-hidden="true" />
                        Renombrar
                      </button>
                      <button
                        type="button"
                        onClick={() => void openDelete(subject)}
                        className={SECONDARY_BUTTON_CLASSES}
                        data-testid="btn-eliminar-materia"
                      >
                        <Trash2 className="h-4 w-4" aria-hidden="true" />
                        Eliminar
                      </button>
                    </div>
                  </>
                )}
              </li>
            ))
          )}
        </ul>
      )}

      {pendingDelete ? (
        <div className="fixed inset-0 z-20 flex items-center justify-center bg-slate-900/40 px-4">
          <div
            role="dialog"
            aria-modal="true"
            data-testid="confirmar-eliminar-materia"
            className="w-full max-w-md rounded-2xl border border-slate-200 bg-white p-6 shadow-xl"
          >
            <div className="flex items-start gap-3">
              <span className="flex h-10 w-10 items-center justify-center rounded-full bg-rose-50 text-rose-600">
                <AlertTriangle className="h-5 w-5" aria-hidden="true" />
              </span>
              <div>
                <h2 className="text-lg font-semibold text-slate-900">
                  Eliminar «{pendingDelete.subject.name}»
                </h2>
                <p className="mt-1 text-sm text-slate-600">
                  {pendingDelete.warning ??
                    (pendingDelete.count > 0
                      ? `Esta materia contiene ${pendingDelete.count} apunte(s). Al eliminarla también se retirarán todos sus apuntes.`
                      : 'La materia no tiene apuntes asociados y se retirará de tu espacio.')}
                </p>
              </div>
            </div>
            <div className="mt-6 flex justify-end gap-2">
              <button
                type="button"
                className={SECONDARY_BUTTON_CLASSES}
                onClick={() => setPendingDelete(null)}
                disabled={deleting}
              >
                Cancelar
              </button>
              <button
                type="button"
                className={PRIMARY_BUTTON_CLASSES}
                onClick={() => void confirmDelete()}
                disabled={deleting}
                data-testid="btn-confirmar-eliminar-materia"
              >
                {deleting ? 'Eliminando…' : 'Confirmar'}
              </button>
            </div>
          </div>
        </div>
      ) : null}
    </section>
  );
}
