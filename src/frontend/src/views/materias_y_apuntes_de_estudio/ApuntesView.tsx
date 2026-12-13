import { useCallback, useEffect, useState } from 'react';
import {
  ArrowLeft,
  CalendarDays,
  Loader2,
  NotebookPen,
  Pencil,
  Plus,
  Trash2,
  AlertTriangle,
} from 'lucide-react';
import { Link, useParams } from 'react-router-dom';

import type { Note, Subject } from '@/api/types';

import { useAuth } from '../acceso_perfil_de_estudio_y_administraci_n_de_cuentas/AuthContext';
import { AccessDenied } from '../acceso_perfil_de_estudio_y_administraci_n_de_cuentas/ProtectedLayout';
import {
  INPUT_CLASSES,
  LABEL_CLASSES,
  PRIMARY_BUTTON_CLASSES,
  SECONDARY_BUTTON_CLASSES,
  errorStatus,
  extractDetail,
  formatDate,
} from '../acceso_perfil_de_estudio_y_administraci_n_de_cuentas/utils';
import {
  createNote,
  deleteNote,
  getSubject,
  listNotes,
  updateNote,
  type NotePayload,
} from './moduleApi';

interface NoteForm {
  title: string;
  content: string;
  note_date: string;
}

const EMPTY_FORM: NoteForm = { title: '', content: '', note_date: '' };

export default function ApuntesView() {
  const { materiaId } = useParams<{ materiaId: string }>();
  const subjectId = Number(materiaId);
  const { user } = useAuth();
  const approved = user?.status === 'approved';

  const [subject, setSubject] = useState<Subject | null>(null);
  const [notes, setNotes] = useState<Note[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [showCreate, setShowCreate] = useState(false);
  const [createForm, setCreateForm] = useState<NoteForm>(EMPTY_FORM);
  const [editingId, setEditingId] = useState<number | null>(null);
  const [editForm, setEditForm] = useState<NoteForm>(EMPTY_FORM);
  const [pendingDelete, setPendingDelete] = useState<Note | null>(null);
  const [saving, setSaving] = useState(false);
  const [deleting, setDeleting] = useState(false);
  const [editSuccess, setEditSuccess] = useState('');
  const [deleteSuccess, setDeleteSuccess] = useState('');

  const load = useCallback(async () => {
    if (!Number.isFinite(subjectId)) {
      setError('La materia no fue encontrada');
      setLoading(false);
      return;
    }
    setLoading(true);
    setError('');
    try {
      const loadedSubject = await getSubject(subjectId);
      setSubject(loadedSubject);
    } catch (subjectError) {
      const status = errorStatus(subjectError);
      if (status === 403) {
        setSubject(null);
        setError('No tienes acceso a esta materia');
      } else if (status === 404) {
        setSubject(null);
        setError('La materia no fue encontrada');
      } else {
        setError(extractDetail(subjectError, 'No se pudo cargar la materia'));
      }
      setLoading(false);
      return;
    }
    try {
      const loadedNotes = await listNotes(subjectId);
      setNotes(loadedNotes);
    } catch (notesError) {
      const status = errorStatus(notesError);
      if (status === 403) {
        setError('No tienes acceso a los apuntes de esta materia');
      } else if (status === 404) {
        setError('La materia no fue encontrada');
      } else {
        setError(extractDetail(notesError, 'No se pudieron cargar los apuntes'));
      }
    } finally {
      setLoading(false);
    }
  }, [subjectId]);

  useEffect(() => {
    if (!approved) {
      setLoading(false);
      return;
    }
    void load();
  }, [approved, load]);

  const handleCreate = async (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    setError('');
    setEditSuccess('');
    setDeleteSuccess('');
    if (!createForm.title.trim()) {
      setError('El título del apunte es obligatorio');
      return;
    }
    if (!createForm.content.trim()) {
      setError('El contenido del apunte es obligatorio');
      return;
    }
    if (!createForm.note_date) {
      setError('La fecha del apunte es obligatoria');
      return;
    }
    setSaving(true);
    try {
      const created = await createNote(subjectId, createForm as NotePayload);
      setNotes((current) => [created, ...current]);
      setCreateForm(EMPTY_FORM);
      setShowCreate(false);
    } catch (createError) {
      setError(extractDetail(createError, 'No se pudo crear el apunte'));
    } finally {
      setSaving(false);
    }
  };

  const startEdit = (note: Note) => {
    setShowCreate(false);
    setError('');
    setEditSuccess('');
    setDeleteSuccess('');
    setEditingId(note.id);
    setEditForm({
      title: note.title,
      content: note.content,
      note_date: note.note_date,
    });
  };

  const handleEdit = async (event: React.FormEvent<HTMLFormElement>, note: Note) => {
    event.preventDefault();
    setError('');
    setEditSuccess('');
    if (!editForm.title.trim()) {
      setError('El título del apunte es obligatorio');
      return;
    }
    if (!editForm.content.trim()) {
      setError('El contenido del apunte es obligatorio');
      return;
    }
    if (!editForm.note_date) {
      setError('La fecha del apunte es obligatoria');
      return;
    }
    setSaving(true);
    try {
      const updated = await updateNote(note.id, editForm as NotePayload);
      setNotes((current) =>
        current.map((item) => (item.id === updated.id ? updated : item)),
      );
      setEditingId(null);
      setEditForm(EMPTY_FORM);
      setEditSuccess('Apunte actualizado correctamente');
    } catch (editError) {
      const status = errorStatus(editError);
      setEditingId(null);
      setEditForm(EMPTY_FORM);
      if (status === 404) {
        setNotes((current) => current.filter((item) => item.id !== note.id));
        setError('El apunte no fue encontrado');
      } else if (status === 403) {
        setError('No tienes acceso a este apunte');
      } else {
        setError(extractDetail(editError, 'No se pudo actualizar el apunte'));
      }
    } finally {
      setSaving(false);
    }
  };

  const confirmDelete = async () => {
    if (!pendingDelete) {
      return;
    }
    setDeleting(true);
    setError('');
    setDeleteSuccess('');
    try {
      await deleteNote(pendingDelete.id);
      setNotes((current) => current.filter((item) => item.id !== pendingDelete.id));
      setDeleteSuccess('Apunte eliminado correctamente');
      setPendingDelete(null);
    } catch (deleteError) {
      const status = errorStatus(deleteError);
      setPendingDelete(null);
      if (status === 404) {
        setNotes((current) =>
          current.filter((item) => item.id !== pendingDelete.id),
        );
        setError('El apunte no fue encontrado');
      } else if (status === 403) {
        setError('No tienes acceso a este apunte');
      } else {
        setError(extractDetail(deleteError, 'No se pudo eliminar el apunte'));
      }
    } finally {
      setDeleting(false);
    }
  };

  if (!approved) {
    return <AccessDenied />;
  }

  return (
    <section className="mx-auto max-w-4xl">
      <div className="mb-6 flex flex-wrap items-start justify-between gap-4">
        <div>
          <Link
            to="/materias"
            className="mb-2 inline-flex items-center gap-1 text-sm font-medium text-indigo-600 hover:underline"
          >
            <ArrowLeft className="h-4 w-4" aria-hidden="true" />
            Volver a materias
          </Link>
          <h1 data-testid="apuntes-title" className="text-xl font-bold text-slate-900">
            {subject ? `Apuntes de ${subject.name}` : 'Apuntes de la materia'}
          </h1>
          <p className="text-sm text-slate-500">
            Registra, corrige y depura los apuntes de esta materia.
          </p>
        </div>
        <button
          type="button"
          onClick={() => {
            setShowCreate(true);
            setEditingId(null);
            setError('');
          }}
          className={PRIMARY_BUTTON_CLASSES}
          data-testid="btn-nuevo-apunte"
        >
          <Plus className="h-4 w-4" aria-hidden="true" />
          Nuevo apunte
        </button>
      </div>

      {error ? (
        <div
          data-testid="apunte-error"
          role="alert"
          className="mb-4 flex items-start gap-2 rounded-lg border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-700"
        >
          <AlertTriangle className="mt-0.5 h-4 w-4" aria-hidden="true" />
          <span>{error}</span>
        </div>
      ) : null}

      {editSuccess ? (
        <div
          data-testid="apunte-edit-success"
          role="status"
          className="mb-4 rounded-lg border border-emerald-200 bg-emerald-50 px-4 py-3 text-sm text-emerald-700"
        >
          {editSuccess}
        </div>
      ) : null}

      {deleteSuccess ? (
        <div
          data-testid="apunte-delete-success"
          role="status"
          className="mb-4 rounded-lg border border-emerald-200 bg-emerald-50 px-4 py-3 text-sm text-emerald-700"
        >
          {deleteSuccess}
        </div>
      ) : null}

      {showCreate ? (
        <form
          noValidate
          onSubmit={handleCreate}
          data-testid="form-nuevo-apunte"
          className="mb-6 rounded-2xl border border-slate-200 bg-white p-5 shadow-sm"
        >
          <h2 className="mb-3 flex items-center gap-2 text-sm font-semibold uppercase tracking-wide text-slate-500">
            <NotebookPen className="h-4 w-4" aria-hidden="true" />
            Nuevo apunte
          </h2>
          <div className="space-y-3">
            <div>
              <label htmlFor="apunte-titulo" className={LABEL_CLASSES}>
                Título del apunte
              </label>
              <input
                id="apunte-titulo"
                value={createForm.title}
                onChange={(event) =>
                  setCreateForm({ ...createForm, title: event.target.value })
                }
                className={INPUT_CLASSES}
                autoComplete="off"
              />
            </div>
            <div>
              <label htmlFor="apunte-contenido" className={LABEL_CLASSES}>
                Contenido
              </label>
              <textarea
                id="apunte-contenido"
                value={createForm.content}
                onChange={(event) =>
                  setCreateForm({ ...createForm, content: event.target.value })
                }
                className={`${INPUT_CLASSES} min-h-[120px]`}
              />
            </div>
            <div>
              <label htmlFor="apunte-fecha" className={LABEL_CLASSES}>
                Fecha
              </label>
              <input
                id="apunte-fecha"
                type="date"
                value={createForm.note_date}
                onChange={(event) =>
                  setCreateForm({ ...createForm, note_date: event.target.value })
                }
                className={INPUT_CLASSES}
              />
            </div>
          </div>
          <div className="mt-4 flex flex-wrap gap-2">
            <button
              type="submit"
              id="btn-crear-apunte"
              className={PRIMARY_BUTTON_CLASSES}
              disabled={saving}
            >
              {saving ? 'Guardando…' : 'Guardar apunte'}
            </button>
            <button
              type="button"
              className={SECONDARY_BUTTON_CLASSES}
              onClick={() => {
                setShowCreate(false);
                setCreateForm(EMPTY_FORM);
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
          Cargando apuntes…
        </div>
      ) : (
        <ul
          data-testid="apuntes-list"
          className="divide-y divide-slate-200 rounded-2xl border border-slate-200 bg-white shadow-sm"
        >
          {notes.length === 0 ? (
            <li
              data-testid="apuntes-empty"
              className="px-4 py-10 text-center text-sm text-slate-500"
            >
              Esta materia todavía no tiene apuntes.
            </li>
          ) : (
            notes.map((note) => (
              <li
                key={note.id}
                data-testid={`apunte-item-${note.id}`}
                className="px-4 py-4"
              >
                {editingId === note.id ? (
                  <form
                    noValidate
                    onSubmit={(event) => handleEdit(event, note)}
                    className="space-y-3"
                  >
                    <div>
                      <label
                        htmlFor={`apunte-editar-titulo-${note.id}`}
                        className={LABEL_CLASSES}
                      >
                        Título del apunte
                      </label>
                      <input
                        id={`apunte-editar-titulo-${note.id}`}
                        value={editForm.title}
                        onChange={(event) =>
                          setEditForm({ ...editForm, title: event.target.value })
                        }
                        className={INPUT_CLASSES}
                      />
                    </div>
                    <div>
                      <label
                        htmlFor={`apunte-editar-contenido-${note.id}`}
                        className={LABEL_CLASSES}
                      >
                        Contenido
                      </label>
                      <textarea
                        id={`apunte-editar-contenido-${note.id}`}
                        value={editForm.content}
                        onChange={(event) =>
                          setEditForm({ ...editForm, content: event.target.value })
                        }
                        className={`${INPUT_CLASSES} min-h-[120px]`}
                      />
                    </div>
                    <div>
                      <label
                        htmlFor={`apunte-editar-fecha-${note.id}`}
                        className={LABEL_CLASSES}
                      >
                        Fecha
                      </label>
                      <input
                        id={`apunte-editar-fecha-${note.id}`}
                        type="date"
                        value={editForm.note_date}
                        onChange={(event) =>
                          setEditForm({ ...editForm, note_date: event.target.value })
                        }
                        className={INPUT_CLASSES}
                      />
                    </div>
                    <div className="flex flex-wrap gap-2">
                      <button
                        type="submit"
                        className={PRIMARY_BUTTON_CLASSES}
                        data-testid="apunte-edit-submit"
                        disabled={saving}
                      >
                        {saving ? 'Guardando…' : 'Guardar cambios'}
                      </button>
                      <button
                        type="button"
                        className={SECONDARY_BUTTON_CLASSES}
                        onClick={() => {
                          setEditingId(null);
                          setEditForm(EMPTY_FORM);
                        }}
                        disabled={saving}
                      >
                        Cancelar
                      </button>
                    </div>
                  </form>
                ) : (
                  <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
                    <div>
                      <h2 className="text-base font-semibold text-slate-900">
                        {note.title}
                      </h2>
                      <p className="mt-1 flex items-center gap-1 text-xs text-slate-500">
                        <CalendarDays className="h-3.5 w-3.5" aria-hidden="true" />
                        {formatDate(note.note_date)}
                      </p>
                      <p className="mt-2 whitespace-pre-line text-sm text-slate-700">
                        {note.content}
                      </p>
                    </div>
                    <div className="flex shrink-0 flex-wrap gap-2">
                      <button
                        type="button"
                        onClick={() => startEdit(note)}
                        className={SECONDARY_BUTTON_CLASSES}
                      >
                        <Pencil className="h-4 w-4" aria-hidden="true" />
                        Editar
                      </button>
                      <button
                        type="button"
                        onClick={() => {
                          setDeleteSuccess('');
                          setEditSuccess('');
                          setPendingDelete(note);
                        }}
                        className={SECONDARY_BUTTON_CLASSES}
                      >
                        <Trash2 className="h-4 w-4" aria-hidden="true" />
                        Eliminar
                      </button>
                    </div>
                  </div>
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
            data-testid="apunte-delete-confirm"
            className="w-full max-w-md rounded-2xl border border-slate-200 bg-white p-6 shadow-xl"
          >
            <div className="flex items-start gap-3">
              <span className="flex h-10 w-10 items-center justify-center rounded-full bg-rose-50 text-rose-600">
                <AlertTriangle className="h-5 w-5" aria-hidden="true" />
              </span>
              <div>
                <h2 className="text-lg font-semibold text-slate-900">
                  Eliminar «{pendingDelete.title}»
                </h2>
                <p className="mt-1 text-sm text-slate-600">
                  El apunte se retirará de esta materia. Esta acción no afecta a los
                  demás apuntes.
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
                data-testid="btn-confirmar-eliminar-apunte"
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
