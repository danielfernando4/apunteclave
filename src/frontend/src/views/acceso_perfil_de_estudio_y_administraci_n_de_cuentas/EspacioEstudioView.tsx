import { useEffect, useState } from 'react';
import { BookOpen, GraduationCap, Loader2, ShieldAlert } from 'lucide-react';
import { Link } from 'react-router-dom';

import type { StudySpace } from '@/api/types';

import { useAuth } from './AuthContext';
import { getSpace } from './moduleApi';
import { extractDetail, formatDate } from './utils';

export default function EspacioEstudioView() {
  const { user } = useAuth();
  const [space, setSpace] = useState<StudySpace | null>(null);
  const [loading, setLoading] = useState(true);
  const [blocked, setBlocked] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    let active = true;
    getSpace()
      .then((result) => {
        if (active) {
          setSpace(result);
        }
      })
      .catch((spaceError) => {
        if (!active) {
          return;
        }
        const statusCode = (spaceError as { status?: number }).status;
        if (statusCode === 401 || statusCode === 403) {
          setBlocked(true);
        } else {
          setError(extractDetail(spaceError, 'No se pudo cargar tu espacio de estudio'));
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
  }, [user?.id]);

  if (loading) {
    return (
      <div className="flex items-center justify-center gap-2 py-12 text-sm text-slate-500">
        <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" />
        Cargando espacio de estudio…
      </div>
    );
  }

  if (blocked) {
    return (
      <div
        data-testid="espacio-bloqueado"
        className="mx-auto max-w-lg rounded-xl border border-rose-200 bg-white p-8 text-center shadow-sm"
      >
        <ShieldAlert className="mx-auto h-10 w-10 text-rose-500" aria-hidden="true" />
        <h2 className="mt-4 text-lg font-semibold text-slate-900">
          No podés acceder a este espacio
        </h2>
        <p className="mt-2 text-sm text-slate-600">
          Iniciá sesión con una cuenta aprobada para ver tu espacio personal de estudio.
        </p>
        <Link to="/login" className="mt-4 inline-flex font-semibold text-indigo-600 underline">
          Ir a iniciar sesión
        </Link>
      </div>
    );
  }

  if (error) {
    return (
      <div
        data-testid="espacio-error"
        className="mx-auto max-w-lg rounded-xl border border-rose-200 bg-white p-8 text-center text-sm text-rose-700 shadow-sm"
      >
        {error}
      </div>
    );
  }

  return (
    <section data-testid="espacio-panel" className="mx-auto max-w-4xl">
      <div className="mb-6 flex items-center gap-3" data-testid="espacio-estudio">
        <span className="flex h-11 w-11 items-center justify-center rounded-xl bg-indigo-50 text-indigo-600">
          <GraduationCap className="h-6 w-6" aria-hidden="true" />
        </span>
        <div>
          <h1 className="text-xl font-bold text-slate-900">Mi espacio de estudio</h1>
          <p className="text-sm text-slate-500">
            Contenido académico asociado únicamente a tu cuenta.
          </p>
        </div>
      </div>

      <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
        <h2 className="mb-4 flex items-center gap-2 text-sm font-semibold uppercase tracking-wide text-slate-500">
          <BookOpen className="h-4 w-4" aria-hidden="true" />
          Contenido disponible
        </h2>
        <ul data-testid="espacio-contenido-list" className="space-y-3">
          {space && space.items.length > 0 ? (
            space.items.map((item) => (
              <li
                key={item.id}
                data-testid={`espacio-item-${item.id}`}
                className="flex items-center justify-between rounded-lg border border-slate-200 bg-slate-50 px-4 py-3"
              >
                <span className="font-medium text-slate-800">{item.title}</span>
                <span className="text-xs text-slate-500">{formatDate(item.created_at)}</span>
              </li>
            ))
          ) : (
            <li
              data-testid="espacio-vacio"
              className="rounded-lg border border-dashed border-slate-300 bg-slate-50 px-4 py-10 text-center text-sm text-slate-500"
            >
              Todavía no hay contenido en tu espacio de estudio.
            </li>
          )}
        </ul>
      </div>
    </section>
  );
}
