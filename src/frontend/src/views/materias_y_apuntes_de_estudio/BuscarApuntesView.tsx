import { useCallback, useEffect, useRef, useState } from 'react';
import { CalendarDays, Loader2, Search, AlertTriangle } from 'lucide-react';

import type { Note, Subject } from '@/api/types';

import { useAuth } from '../acceso_perfil_de_estudio_y_administraci_n_de_cuentas/AuthContext';
import { AccessDenied } from '../acceso_perfil_de_estudio_y_administraci_n_de_cuentas/ProtectedLayout';
import {
  INPUT_CLASSES,
  LABEL_CLASSES,
  PRIMARY_BUTTON_CLASSES,
  extractDetail,
  formatDate,
} from '../acceso_perfil_de_estudio_y_administraci_n_de_cuentas/utils';
import { listSubjects, searchNotes } from './moduleApi';

export default function BuscarApuntesView() {
  const { user } = useAuth();
  const approved = user?.status === 'approved';

  const [subjects, setSubjects] = useState<Subject[]>([]);
  const [keyword, setKeyword] = useState('');
  const [subjectFilter, setSubjectFilter] = useState('');
  const [notes, setNotes] = useState<Note[]>([]);
  const [total, setTotal] = useState(0);
  const [message, setMessage] = useState('');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const sequence = useRef(0);

  const runSearch = useCallback(async (term: string, subjectValue: string) => {
    const current = sequence.current + 1;
    sequence.current = current;
    setLoading(true);
    setError('');
    try {
      const result = await searchNotes({
        q: term,
        materia_id: subjectValue ? Number(subjectValue) : undefined,
      });
      if (sequence.current !== current) {
        return;
      }
      setNotes(result.items);
      setTotal(result.total);
      setMessage(
        result.message ?? 'No se encontraron apuntes con los criterios indicados.',
      );
    } catch (searchError) {
      if (sequence.current !== current) {
        return;
      }
      setNotes([]);
      setTotal(0);
      setMessage('');
      setError(extractDetail(searchError, 'No se pudieron buscar los apuntes'));
    } finally {
      if (sequence.current === current) {
        setLoading(false);
      }
    }
  }, []);

  useEffect(() => {
    if (!approved) {
      setLoading(false);
      return;
    }
    let active = true;
    listSubjects()
      .then((result) => {
        if (active) {
          setSubjects(result);
        }
      })
      .catch((subjectError) => {
        if (active) {
          setError(extractDetail(subjectError, 'No se pudieron cargar tus materias'));
        }
      });
    void runSearch('', '');
    return () => {
      active = false;
    };
  }, [approved, runSearch]);

  const handleSubmit = (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    void runSearch(keyword, subjectFilter);
  };

  if (!approved) {
    return <AccessDenied />;
  }

  return (
    <section className="mx-auto max-w-4xl">
      <div className="mb-6 flex items-start gap-3">
        <span className="flex h-11 w-11 items-center justify-center rounded-xl bg-indigo-50 text-indigo-600">
          <Search className="h-6 w-6" aria-hidden="true" />
        </span>
        <div>
          <h1 data-testid="buscar-title" className="text-xl font-bold text-slate-900">
            Buscar apuntes
          </h1>
          <p className="text-sm text-slate-500">
            Encuentra apuntes por palabra clave o filtra por materia.
          </p>
        </div>
      </div>

      {error ? (
        <div
          data-testid="apuntes-error"
          role="alert"
          className="mb-4 flex items-start gap-2 rounded-lg border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-700"
        >
          <AlertTriangle className="mt-0.5 h-4 w-4" aria-hidden="true" />
          <span>{error}</span>
        </div>
      ) : null}

      <form
        noValidate
        onSubmit={handleSubmit}
        className="mb-6 grid gap-3 rounded-2xl border border-slate-200 bg-white p-5 shadow-sm sm:grid-cols-[1fr_220px_auto] sm:items-end"
      >
        <div>
          <label htmlFor="apuntes-search-input" className={LABEL_CLASSES}>
            Palabra clave
          </label>
          <input
            id="apuntes-search-input"
            data-testid="apuntes-search-input"
            value={keyword}
            onChange={(event) => setKeyword(event.target.value)}
            className={INPUT_CLASSES}
            placeholder="Ej. gradiente"
            autoComplete="off"
          />
        </div>
        <div>
          <label htmlFor="apuntes-materia-filter" className={LABEL_CLASSES}>
            Materia
          </label>
          <select
            id="apuntes-materia-filter"
            data-testid="apuntes-materia-filter"
            value={subjectFilter}
            onChange={(event) => {
              setSubjectFilter(event.target.value);
              void runSearch(keyword, event.target.value);
            }}
            className={INPUT_CLASSES}
          >
            <option value="">Todas las materias</option>
            {subjects.map((subject) => (
              <option key={subject.id} value={subject.id}>
                {subject.name}
              </option>
            ))}
          </select>
        </div>
        <button type="submit" className={PRIMARY_BUTTON_CLASSES} disabled={loading}>
          <Search className="h-4 w-4" aria-hidden="true" />
          Buscar
        </button>
      </form>

      {loading ? (
        <div className="flex items-center justify-center gap-2 py-12 text-sm text-slate-500">
          <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" />
          Buscando apuntes…
        </div>
      ) : (
        <ul
          data-testid="apuntes-list"
          className="divide-y divide-slate-200 rounded-2xl border border-slate-200 bg-white shadow-sm"
        >
          {total === 0 ? (
            <li
              data-testid="apuntes-empty"
              className="px-4 py-10 text-center text-sm text-slate-500"
            >
              {message || 'No se encontraron apuntes con los criterios indicados.'}
            </li>
          ) : (
            notes.map((note) => (
              <li key={note.id} data-testid={`apunte-item-${note.id}`} className="px-4 py-4">
                <h2 className="text-base font-semibold text-slate-900">{note.title}</h2>
                <p className="mt-1 flex items-center gap-1 text-xs text-slate-500">
                  <CalendarDays className="h-3.5 w-3.5" aria-hidden="true" />
                  {formatDate(note.note_date)}
                </p>
                <p className="mt-2 whitespace-pre-line text-sm text-slate-700">
                  {note.content}
                </p>
              </li>
            ))
          )}
        </ul>
      )}
    </section>
  );
}
