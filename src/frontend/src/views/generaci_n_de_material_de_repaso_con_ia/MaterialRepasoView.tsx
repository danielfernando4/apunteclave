import { useCallback, useEffect, useState } from 'react';
import {
  AlertTriangle,
  CheckCircle2,
  FileText,
  Layers,
  Loader2,
  Plus,
  Sparkles,
  Trash2,
} from 'lucide-react';
import { Link } from 'react-router-dom';

import { useAuth } from '../acceso_perfil_de_estudio_y_administraci_n_de_cuentas/AuthContext';
import { AccessDenied } from '../acceso_perfil_de_estudio_y_administraci_n_de_cuentas/ProtectedLayout';
import {
  PRIMARY_BUTTON_CLASSES,
  SECONDARY_BUTTON_CLASSES,
  errorStatus,
  extractDetail,
  formatDate,
} from '../acceso_perfil_de_estudio_y_administraci_n_de_cuentas/utils';
import {
  deleteMaterialById,
  listCards,
  listMaterials,
  listSavedMaterials,
  type Material,
  type MaterialKind,
} from './moduleApi';

const KIND_LABELS: Record<MaterialKind, string> = {
  guia: 'Guía de estudio',
  conceptos: 'Conceptos clave',
  cuestionario: 'Cuestionario',
  tarjetas: 'Tarjetas de repaso',
};

const KIND_BADGES: Record<MaterialKind, string> = {
  guia: 'bg-indigo-100 text-indigo-800 border border-indigo-200',
  conceptos: 'bg-amber-100 text-amber-800 border border-amber-200',
  cuestionario: 'bg-emerald-100 text-emerald-800 border border-emerald-200',
  tarjetas: 'bg-sky-100 text-sky-800 border border-sky-200',
};

export default function MaterialRepasoView() {
  const { user } = useAuth();
  const approved = user?.status === 'approved';

  const [materials, setMaterials] = useState<Material[]>([]);
  const [savedMaterials, setSavedMaterials] = useState<Material[]>([]);
  const [cards, setCards] = useState<Material[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [pendingDelete, setPendingDelete] = useState<Material | null>(null);
  const [deleting, setDeleting] = useState(false);
  const [deleteMessage, setDeleteMessage] = useState('');

  const loadMaterials = useCallback(async () => {
    setLoading(true);
    setError('');
    try {
      const data = await listMaterials();
      setMaterials(data);
    } catch (loadError) {
      setError(extractDetail(loadError, 'No se pudo cargar tu material de repaso'));
    } finally {
      setLoading(false);
    }
  }, []);

  const loadSecondary = useCallback(async () => {
    try {
      setSavedMaterials(await listSavedMaterials());
    } catch {
      setSavedMaterials([]);
    }
    try {
      setCards(await listCards());
    } catch {
      setCards([]);
    }
  }, []);

  useEffect(() => {
    if (!approved) {
      setLoading(false);
      return;
    }
    void loadMaterials();
    void loadSecondary();
  }, [approved, loadMaterials, loadSecondary]);

  const confirmDelete = async () => {
    if (!pendingDelete) {
      return;
    }
    setDeleting(true);
    setError('');
    try {
      await deleteMaterialById(pendingDelete.id);
      const removedId = pendingDelete.id;
      setMaterials((current) => current.filter((item) => item.id !== removedId));
      setSavedMaterials((current) =>
        current.filter((item) => item.id !== removedId),
      );
      setCards((current) => current.filter((item) => item.id !== removedId));
      setPendingDelete(null);
      setDeleteMessage('El material de repaso fue eliminado');
    } catch (deleteError) {
      const statusCode = errorStatus(deleteError);
      if (statusCode === 404) {
        const removedId = pendingDelete.id;
        setMaterials((current) => current.filter((item) => item.id !== removedId));
        setSavedMaterials((current) =>
          current.filter((item) => item.id !== removedId),
        );
        setCards((current) => current.filter((item) => item.id !== removedId));
        setPendingDelete(null);
        setError('El material de repaso no fue encontrado');
      } else if (statusCode === 403) {
        setError('No tienes acceso a este material de repaso');
      } else if (statusCode === 423) {
        setError(
          'El material de repaso está en uso y no puede eliminarse en este momento.',
        );
      } else {
        setError(
          extractDetail(deleteError, 'No se pudo eliminar el material de repaso'),
        );
      }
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
            <Layers className="h-6 w-6" aria-hidden="true" />
          </span>
          <div>
            <h1 className="text-xl font-bold text-slate-900">Mi material de repaso</h1>
            <p className="text-sm text-slate-500">
              Revisa, practica y mantén depurado el material generado con IA.
            </p>
          </div>
        </div>
        <Link to="/material-repaso/generar" className={PRIMARY_BUTTON_CLASSES}>
          <Plus className="h-4 w-4" aria-hidden="true" />
          Generar material
        </Link>
      </div>

      {deleteMessage ? (
        <div
          data-testid="material-eliminado-ok"
          className="mb-4 flex items-center gap-2 rounded-lg border border-emerald-200 bg-emerald-50 px-3 py-2 text-sm text-emerald-800"
        >
          <CheckCircle2 className="h-4 w-4" aria-hidden="true" />
          <span>{deleteMessage}</span>
        </div>
      ) : null}

      {error ? (
        <div
          role="alert"
          className="mb-4 flex items-start gap-2 rounded-lg border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-700"
        >
          <AlertTriangle className="mt-0.5 h-4 w-4" aria-hidden="true" />
          <span>{error}</span>
        </div>
      ) : null}

      <div data-testid="material-repaso-lista">
        {loading ? (
          <div className="flex items-center justify-center gap-2 py-12 text-sm text-slate-500">
            <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" />
            Cargando material de repaso…
          </div>
        ) : (
          <ul
            data-testid="material-list"
            className="divide-y divide-slate-200 rounded-2xl border border-slate-200 bg-white shadow-sm"
          >
            {materials.length === 0 ? (
              <li className="px-4 py-10 text-center text-sm text-slate-500">
                Todavía no tienes material de repaso. Genera el primero desde tus
                apuntes.
              </li>
            ) : (
              materials.map((material) => (
                <li
                  key={material.id}
                  data-testid={`material-item-${material.id}`}
                  className="flex flex-col gap-3 px-4 py-4 sm:flex-row sm:items-center sm:justify-between"
                >
                  <div className="flex items-start gap-3">
                    <span className="flex h-9 w-9 items-center justify-center rounded-lg bg-slate-100 text-slate-600">
                      <FileText className="h-4 w-4" aria-hidden="true" />
                    </span>
                    <div>
                      <div className="flex flex-wrap items-center gap-2">
                        <span
                          className={`inline-flex items-center gap-1 rounded-full px-2.5 py-0.5 text-xs font-semibold ${KIND_BADGES[material.kind]}`}
                        >
                          {KIND_LABELS[material.kind]}
                        </span>
                        <span className="text-xs font-medium text-slate-500">
                          {material.status === 'guardado' ? 'Guardado' : 'En revisión'}
                        </span>
                      </div>
                      <p className="mt-1 text-xs text-slate-400">
                        Creado el {formatDate(material.created_at)}
                      </p>
                    </div>
                  </div>
                  <div className="flex flex-wrap gap-2">
                    <Link
                      to={`/material-repaso/${material.id}`}
                      className={SECONDARY_BUTTON_CLASSES}
                    >
                      <Sparkles className="h-4 w-4" aria-hidden="true" />
                      Ver detalle
                    </Link>
                    <button
                      type="button"
                      onClick={() => {
                        setDeleteMessage('');
                        setPendingDelete(material);
                      }}
                      className={SECONDARY_BUTTON_CLASSES}
                      data-testid="btn-eliminar"
                    >
                      <Trash2 className="h-4 w-4" aria-hidden="true" />
                      Eliminar
                    </button>
                  </div>
                </li>
              ))
            )}
          </ul>
        )}
      </div>

      <div className="mt-8 grid gap-6 lg:grid-cols-2">
        <section>
          <h2 className="mb-2 text-sm font-semibold uppercase tracking-wide text-slate-500">
            Material guardado
          </h2>
          <ul
            data-testid="material-guardado-list"
            className="divide-y divide-slate-200 rounded-2xl border border-slate-200 bg-white shadow-sm"
          >
            {savedMaterials.length === 0 ? (
              <li className="px-4 py-6 text-center text-sm text-slate-500">
                Aún no has guardado material de repaso.
              </li>
            ) : (
              savedMaterials.map((material) => (
                <li key={material.id} className="px-4 py-3 text-sm text-slate-700">
                  <span className="font-medium">{KIND_LABELS[material.kind]}</span>
                  <span className="ml-2 text-xs text-slate-400">
                    {formatDate(material.saved_at)}
                  </span>
                </li>
              ))
            )}
          </ul>
        </section>

        <section>
          <h2 className="mb-2 text-sm font-semibold uppercase tracking-wide text-slate-500">
            Tarjetas de repaso
          </h2>
          <ul
            data-testid="tarjetas-list"
            className="divide-y divide-slate-200 rounded-2xl border border-slate-200 bg-white shadow-sm"
          >
            {cards.length === 0 ? (
              <li className="px-4 py-6 text-center text-sm text-slate-500">
                No tienes tarjetas de repaso todavía.
              </li>
            ) : (
              cards.map((material) => (
                <li key={material.id} className="px-4 py-3 text-sm text-slate-700">
                  <span className="font-medium">
                    {material.payload.cards?.length ?? 0} tarjeta(s)
                  </span>
                  <span className="ml-2 text-xs text-slate-400">
                    {formatDate(material.created_at)}
                  </span>
                </li>
              ))
            )}
          </ul>
        </section>
      </div>

      {pendingDelete ? (
        <div className="fixed inset-0 z-20 flex items-center justify-center bg-slate-900/40 px-4">
          <div
            role="dialog"
            aria-modal="true"
            data-testid="confirmar-eliminar-material"
            className="w-full max-w-md rounded-2xl border border-slate-200 bg-white p-6 shadow-xl"
          >
            <div className="flex items-start gap-3">
              <span className="flex h-10 w-10 items-center justify-center rounded-full bg-rose-50 text-rose-600">
                <AlertTriangle className="h-5 w-5" aria-hidden="true" />
              </span>
              <div>
                <h2 className="text-lg font-semibold text-slate-900">
                  Eliminar material de repaso
                </h2>
                <p className="mt-1 text-sm text-slate-600">
                  El material se retirará de tu espacio personal. Tus apuntes de
                  origen no se modifican.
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
              >
                {deleting ? (
                  <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" />
                ) : (
                  <Trash2 className="h-4 w-4" aria-hidden="true" />
                )}
                Confirmar eliminación
              </button>
            </div>
          </div>
        </div>
      ) : null}
    </section>
  );
}
