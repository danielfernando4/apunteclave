import { useCallback, useEffect, useState } from 'react';
import {
  AlertTriangle,
  ArrowLeft,
  CheckCircle2,
  Loader2,
  Save,
  Send,
  Trash2,
} from 'lucide-react';
import { Link, useParams } from 'react-router-dom';

import { useAuth } from '../acceso_perfil_de_estudio_y_administraci_n_de_cuentas/AuthContext';
import { AccessDenied } from '../acceso_perfil_de_estudio_y_administraci_n_de_cuentas/ProtectedLayout';
import {
  INPUT_CLASSES,
  PRIMARY_BUTTON_CLASSES,
  SECONDARY_BUTTON_CLASSES,
  errorStatus,
  extractDetail,
  formatDate,
} from '../acceso_perfil_de_estudio_y_administraci_n_de_cuentas/utils';
import { MaterialContent } from './MaterialContent';
import {
  deleteMaterial,
  getMaterial,
  getMaterialById,
  saveReviewedMaterial,
  submitAnswers,
  type Material,
} from './moduleApi';

export default function MaterialDetalleView() {
  const { user } = useAuth();
  const { materialId } = useParams<{ materialId: string }>();
  const approved = user?.status === 'approved';

  const [material, setMaterial] = useState<Material | null>(null);
  const [loading, setLoading] = useState(true);
  const [forbidden, setForbidden] = useState(false);
  const [error, setError] = useState('');
  const [answers, setAnswers] = useState<Record<number, string>>({});
  const [submitting, setSubmitting] = useState(false);
  const [submitMessage, setSubmitMessage] = useState('');
  const [saving, setSaving] = useState(false);
  const [savedMessage, setSavedMessage] = useState('');
  const [discarding, setDiscarding] = useState(false);
  const [discarded, setDiscarded] = useState(false);

  const numericId = Number(materialId);

  const loadMaterial = useCallback(async () => {
    if (!Number.isFinite(numericId)) {
      setError('El material de repaso no fue encontrado');
      setLoading(false);
      return;
    }
    setLoading(true);
    setError('');
    try {
      const data = await getMaterialById(numericId);
      setMaterial(data);
      setAnswers({});
    } catch (loadError) {
      const statusCode = errorStatus(loadError);
      if (statusCode === 403) {
        setForbidden(true);
      } else if (statusCode === 404) {
        setError('El material de repaso no fue encontrado');
      } else {
        setError(
          extractDetail(loadError, 'No se pudo cargar el material de repaso'),
        );
      }
    } finally {
      setLoading(false);
    }
  }, [numericId]);

  useEffect(() => {
    if (!approved) {
      setLoading(false);
      return;
    }
    void loadMaterial();
  }, [approved, loadMaterial]);

  const questions = material?.payload.questions ?? [];

  const handleSubmitAnswers = async () => {
    if (!material || submitting) {
      return;
    }
    setSubmitting(true);
    setError('');
    setSubmitMessage('');
    try {
      const payload = questions.map((_, index) => ({
        question_index: index,
        answer_text: (answers[index] ?? '').trim() || 'Sin respuesta',
      }));
      await submitAnswers(material.id, payload);
      setSubmitMessage(
        'Respuestas registradas. Esta autoevaluación no se califica automáticamente.',
      );
      try {
        const refreshed = await getMaterial(material.id);
        setMaterial(refreshed);
      } catch {
        // La vista previa ya está disponible; una recarga fallida no bloquea el envío.
      }
    } catch (submitError) {
      setError(extractDetail(submitError, 'No se pudieron registrar las respuestas'));
    } finally {
      setSubmitting(false);
    }
  };

  const handleSave = async () => {
    if (!material || saving) {
      return;
    }
    setSaving(true);
    setError('');
    setSavedMessage('');
    try {
      const updated = await saveReviewedMaterial({
        material_id: material.id,
        subject_id: material.subject_id,
        source_note_ids: material.source_note_ids,
      });
      setMaterial(updated);
      setSavedMessage('El material de repaso quedó guardado');
    } catch (saveError) {
      setError(extractDetail(saveError, 'No se pudo guardar el material de repaso'));
    } finally {
      setSaving(false);
    }
  };

  const handleDiscard = async () => {
    if (!material || discarding) {
      return;
    }
    setDiscarding(true);
    setError('');
    try {
      await deleteMaterial(material.id);
      setDiscarded(true);
    } catch (discardError) {
      const statusCode = errorStatus(discardError);
      if (statusCode === 403) {
        setForbidden(true);
      } else if (statusCode === 404) {
        setError('El material de repaso no fue encontrado');
      } else if (statusCode === 409) {
        setError(
          extractDetail(
            discardError,
            'Solo puedes descartar material que se encuentre en revisión.',
          ),
        );
      } else {
        setError(
          extractDetail(
            discardError,
            'No se pudo descartar el material generado',
          ),
        );
      }
    } finally {
      setDiscarding(false);
    }
  };

  if (!approved || forbidden) {
    return <AccessDenied />;
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center gap-2 py-12 text-sm text-slate-500">
        <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" />
        Cargando material de repaso…
      </div>
    );
  }

  if (discarded) {
    return (
      <section className="mx-auto max-w-3xl">
        <div
          data-testid="material-descartado-ok"
          className="flex items-center gap-2 rounded-lg border border-amber-200 bg-amber-50 px-3 py-2 text-sm text-amber-800"
        >
          <Trash2 className="h-4 w-4" aria-hidden="true" />
          <span>El material generado fue descartado</span>
        </div>
        <Link to="/material-repaso" className={`${SECONDARY_BUTTON_CLASSES} mt-4`}>
          <ArrowLeft className="h-4 w-4" aria-hidden="true" />
          Volver al listado
        </Link>
      </section>
    );
  }

  if (!material) {
    return (
      <section className="mx-auto max-w-3xl">
        <div
          role="alert"
          className="flex items-start gap-2 rounded-lg border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-700"
        >
          <AlertTriangle className="mt-0.5 h-4 w-4" aria-hidden="true" />
          <span>{error || 'El material de repaso no fue encontrado'}</span>
        </div>
        <Link to="/material-repaso" className={`${SECONDARY_BUTTON_CLASSES} mt-4`}>
          <ArrowLeft className="h-4 w-4" aria-hidden="true" />
          Volver al listado
        </Link>
      </section>
    );
  }

  return (
    <section className="mx-auto max-w-3xl" data-testid="material-detalle">
      <div className="mb-4 flex items-center justify-between gap-3">
        <Link to="/material-repaso" className={SECONDARY_BUTTON_CLASSES}>
          <ArrowLeft className="h-4 w-4" aria-hidden="true" />
          Volver al listado
        </Link>
        <span className="text-xs font-medium text-slate-500">
          Creado el {formatDate(material.created_at)}
        </span>
      </div>

      {error ? (
        <div
          role="alert"
          className="mb-4 flex items-start gap-2 rounded-lg border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-700"
        >
          <AlertTriangle className="mt-0.5 h-4 w-4" aria-hidden="true" />
          <span>{error}</span>
        </div>
      ) : null}

      {savedMessage ? (
        <div
          data-testid="material-guardado-ok"
          className="mb-4 flex items-center gap-2 rounded-lg border border-emerald-200 bg-emerald-50 px-3 py-2 text-sm text-emerald-800"
        >
          <CheckCircle2 className="h-4 w-4" aria-hidden="true" />
          <span>{savedMessage}</span>
        </div>
      ) : null}

      <div
        data-testid="material-contenido"
        className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm"
      >
        <MaterialContent payload={material.payload} />
      </div>

      {material.kind === 'cuestionario' ? (
        <div className="mt-6 rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
          <h2 className="text-lg font-semibold text-slate-900">
            Autoevaluación
          </h2>
          <p className="mt-1 text-sm text-slate-500">
            Responde las preguntas para medir tu comprensión. No se califica
            automáticamente.
          </p>
          <form
            noValidate
            className="mt-4 space-y-4"
            onSubmit={(event) => {
              event.preventDefault();
              void handleSubmitAnswers();
            }}
          >
            {questions.map((question, index) => (
              <div key={index}>
                <label
                  htmlFor={`respuesta-${index}`}
                  className="mb-1 block text-sm font-medium text-slate-700"
                >
                  Respuesta {index + 1}: {question.question ?? question.prompt}
                </label>
                <textarea
                  id={`respuesta-${index}`}
                  className={INPUT_CLASSES}
                  rows={2}
                  value={answers[index] ?? ''}
                  onChange={(event) =>
                    setAnswers((current) => ({
                      ...current,
                      [index]: event.target.value,
                    }))
                  }
                  disabled={submitting}
                />
              </div>
            ))}
            <button
              type="submit"
              className={PRIMARY_BUTTON_CLASSES}
              disabled={submitting}
              data-testid="btn-enviar-respuestas"
            >
              {submitting ? (
                <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" />
              ) : (
                <Send className="h-4 w-4" aria-hidden="true" />
              )}
              Enviar respuestas
            </button>
          </form>
          {submitMessage ? (
            <div
              data-testid="respuestas-ok"
              className="mt-4 flex items-center gap-2 rounded-lg border border-emerald-200 bg-emerald-50 px-3 py-2 text-sm text-emerald-800"
            >
              <CheckCircle2 className="h-4 w-4" aria-hidden="true" />
              <span>{submitMessage}</span>
            </div>
          ) : null}
        </div>
      ) : null}

      {material.status === 'en_revision' ? (
        <div className="mt-6 flex flex-wrap gap-2">
          <button
            type="button"
            onClick={() => void handleSave()}
            disabled={saving}
            className={PRIMARY_BUTTON_CLASSES}
            data-testid="btn-guardar-detalle"
          >
            {saving ? (
              <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" />
            ) : (
              <Save className="h-4 w-4" aria-hidden="true" />
            )}
            Guardar material
          </button>
          <button
            type="button"
            onClick={() => void handleDiscard()}
            disabled={discarding}
            className={SECONDARY_BUTTON_CLASSES}
            data-testid="btn-descartar-detalle"
          >
            {discarding ? (
              <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" />
            ) : (
              <Trash2 className="h-4 w-4" aria-hidden="true" />
            )}
            Descartar material
          </button>
        </div>
      ) : null}
    </section>
  );
}
