import { useCallback, useEffect, useMemo, useState } from 'react';
import {
  AlertTriangle,
  CheckCircle2,
  FileText,
  Loader2,
  Save,
  Sparkles,
  Trash2,
} from 'lucide-react';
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
import { listSubjects } from '../materias_y_apuntes_de_estudio/moduleApi';
import { MaterialContent } from './MaterialContent';
import {
  deleteMaterial,
  generateCards,
  generateMaterial,
  listAvailableNotes,
  saveMaterial,
  type AvailableNote,
  type Material,
  type MaterialKind,
} from './moduleApi';

interface KindOption {
  value: string;
  kind: MaterialKind;
  label: string;
  testId: string;
}

const KIND_OPTIONS: KindOption[] = [
  { value: 'guia_estudio', kind: 'guia', label: 'Guía de estudio', testId: 'btn-generar-guia' },
  { value: 'conceptos', kind: 'conceptos', label: 'Conceptos clave', testId: 'btn-extraer-conceptos' },
  { value: 'cuestionario', kind: 'cuestionario', label: 'Cuestionario', testId: 'btn-generar-cuestionario' },
  { value: 'tarjetas_repaso', kind: 'tarjetas', label: 'Tarjetas de repaso', testId: 'btn-generar-tarjetas' },
];

type AvisoCode =
  | 'no-notes'
  | 'no-key'
  | 'invalid-key'
  | 'provider'
  | 'insufficient'
  | 'generic';

interface Aviso {
  message: string;
  code: AvisoCode;
}

const AVISO_TEST_IDS: Record<AvisoCode, string> = {
  'no-notes': 'aviso-sin-apuntes',
  'no-key': 'aviso-clave-no-configurada',
  'invalid-key': 'aviso-clave-invalida',
  provider: 'aviso-fallo-proveedor',
  insufficient: 'aviso-texto-insuficiente',
  generic: 'aviso-generico',
};

export default function GenerarMaterialView() {
  const { user } = useAuth();
  const approved = user?.status === 'approved';

  const [subjects, setSubjects] = useState<Subject[]>([]);
  const [subjectName, setSubjectName] = useState('');
  const [availableNotes, setAvailableNotes] = useState<AvailableNote[]>([]);
  const [selectedNotes, setSelectedNotes] = useState<number[]>([]);
  const [kindValue, setKindValue] = useState('guia_estudio');
  const [generated, setGenerated] = useState<Material | null>(null);
  const [aviso, setAviso] = useState<Aviso | null>(null);
  const [busy, setBusy] = useState(false);
  const [saving, setSaving] = useState(false);
  const [discarding, setDiscarding] = useState(false);
  const [loadingNotes, setLoadingNotes] = useState(false);
  const [savedMessage, setSavedMessage] = useState('');
  const [discardMessage, setDiscardMessage] = useState('');

  const currentKind = useMemo(
    () => KIND_OPTIONS.find((option) => option.value === kindValue) ?? KIND_OPTIONS[0],
    [kindValue],
  );

  const selectedSubject = useMemo(
    () => subjects.find((subject) => subject.name === subjectName) ?? null,
    [subjects, subjectName],
  );

  const notes = useMemo(
    () =>
      selectedSubject
        ? availableNotes.filter((note) => note.subject_id === selectedSubject.id)
        : [],
    [availableNotes, selectedSubject],
  );

  const loadSubjects = useCallback(async () => {
    try {
      const data = await listSubjects();
      setSubjects(data);
    } catch (error) {
      setAviso({
        message: extractDetail(error, 'No se pudieron cargar tus materias'),
        code: 'generic',
      });
    }
  }, []);

  const loadAvailableNotes = useCallback(async () => {
    setLoadingNotes(true);
    try {
      const data = await listAvailableNotes();
      setAvailableNotes(data);
    } catch (error) {
      setAviso({
        message: extractDetail(error, 'No se pudieron cargar los apuntes'),
        code: 'generic',
      });
    } finally {
      setLoadingNotes(false);
    }
  }, []);

  useEffect(() => {
    if (!approved) {
      return;
    }
    void loadSubjects();
    void loadAvailableNotes();
  }, [approved, loadAvailableNotes, loadSubjects]);

  useEffect(() => {
    setSelectedNotes([]);
    setGenerated(null);
  }, [selectedSubject]);

  const toggleNote = (noteId: number) => {
    setSelectedNotes((current) =>
      current.includes(noteId)
        ? current.filter((id) => id !== noteId)
        : [...current, noteId],
    );
  };

  const handleGenerate = async () => {
    setAviso(null);
    setSavedMessage('');
    setDiscardMessage('');
    if (selectedNotes.length === 0) {
      setAviso({
        message: 'Debe seleccionar al menos un apunte para generar material de repaso.',
        code: 'no-notes',
      });
      return;
    }
    setBusy(true);
    try {
      const kind = currentKind.kind;
      const result =
        kind === 'tarjetas'
          ? await generateCards(selectedNotes)
          : await generateMaterial(kind, selectedNotes);
      setGenerated(result);
    } catch (error) {
      const statusCode = errorStatus(error);
      const detail = extractDetail(error, 'No se pudo generar el material de repaso');
      setGenerated(null);
      if (statusCode === 409 && /clave de DeepSeek configurada/i.test(detail)) {
        setAviso({ message: detail, code: 'no-key' });
      } else if (statusCode === 422 && /no es aceptada/i.test(detail)) {
        setAviso({ message: detail, code: 'invalid-key' });
      } else if (statusCode === 502) {
        setAviso({ message: detail, code: 'provider' });
      } else if (statusCode === 422 && /insuficiente/i.test(detail)) {
        setAviso({ message: detail, code: 'insufficient' });
      } else {
        setAviso({ message: detail, code: 'generic' });
      }
    } finally {
      setBusy(false);
    }
  };

  const handleSave = async () => {
    if (!generated || saving) {
      return;
    }
    setSaving(true);
    setAviso(null);
    try {
      const updated = await saveMaterial(generated.id);
      setGenerated(updated);
      setSavedMessage('El material de repaso quedó guardado');
    } catch (error) {
      setAviso({
        message: extractDetail(error, 'No se pudo guardar el material de repaso'),
        code: 'generic',
      });
    } finally {
      setSaving(false);
    }
  };

  const handleDiscard = async () => {
    if (!generated || discarding) {
      return;
    }
    setDiscarding(true);
    setAviso(null);
    setSavedMessage('');
    try {
      await deleteMaterial(generated.id);
      setGenerated(null);
      setDiscardMessage('El material generado fue descartado');
    } catch (error) {
      setAviso({
        message: extractDetail(error, 'No se pudo descartar el material generado'),
        code: 'generic',
      });
    } finally {
      setDiscarding(false);
    }
  };

  if (!approved) {
    return <AccessDenied />;
  }

  const showKeyLink = aviso?.code === 'no-key' || aviso?.code === 'invalid-key';

  return (
    <section className="mx-auto max-w-5xl">
      <div className="mb-6 flex items-start gap-3">
        <span className="flex h-11 w-11 items-center justify-center rounded-xl bg-indigo-50 text-indigo-600">
          <Sparkles className="h-6 w-6" aria-hidden="true" />
        </span>
        <div>
          <h1 className="text-xl font-bold text-slate-900">Generar material de repaso</h1>
          <p className="text-sm text-slate-500">
            Selecciona tus apuntes y usa tu clave de DeepSeek para crear guías,
            conceptos, cuestionarios o tarjetas.
          </p>
        </div>
      </div>

      {aviso ? (
        <div
          data-testid="aviso-generacion"
          role="alert"
          className="mb-4 flex items-start gap-2 rounded-lg border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-700"
        >
          <AlertTriangle className="mt-0.5 h-4 w-4" aria-hidden="true" />
          <div>
            <p data-testid={AVISO_TEST_IDS[aviso.code]}>{aviso.message}</p>
            {showKeyLink ? (
              <Link
                to="/perfil/clave-deepseek"
                className="mt-1 inline-block font-semibold text-indigo-700 underline"
              >
                Configurar mi clave de DeepSeek
              </Link>
            ) : null}
          </div>
        </div>
      ) : null}

      <form
        noValidate
        className="space-y-4 rounded-2xl border border-slate-200 bg-white p-5 shadow-sm"
      >
        <div>
          <label htmlFor="repaso-materia" className={LABEL_CLASSES}>
            Materia
          </label>
          <select
            id="repaso-materia"
            value={subjectName}
            onChange={(event) => setSubjectName(event.target.value)}
            className={INPUT_CLASSES}
            data-testid="select-materia"
          >
            <option value="">Selecciona una materia</option>
            {subjects.map((subject) => (
              <option key={subject.id} value={subject.name}>
                {subject.name}
              </option>
            ))}
          </select>
        </div>

        <div>
          <label htmlFor="repaso-tipo" className={LABEL_CLASSES}>
            Tipo de material
          </label>
          <select
            id="repaso-tipo"
            value={kindValue}
            onChange={(event) => setKindValue(event.target.value)}
            className={INPUT_CLASSES}
            data-testid="select-tipo-material"
          >
            {KIND_OPTIONS.map((option) => (
              <option key={option.value} value={option.value}>
                {option.label}
              </option>
            ))}
          </select>
        </div>

        <div>
          <p className={LABEL_CLASSES}>Apuntes de la materia</p>
          {loadingNotes ? (
            <div className="flex items-center gap-2 py-3 text-sm text-slate-500">
              <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" />
              Cargando apuntes…
            </div>
          ) : !selectedSubject ? (
            <p className="py-2 text-sm text-slate-500">
              Selecciona una materia para ver tus apuntes.
            </p>
          ) : notes.length === 0 ? (
            <p className="py-2 text-sm text-slate-500">
              Esta materia todavía no tiene apuntes.
            </p>
          ) : (
            <ul className="space-y-2" data-testid="apuntes-seleccion">
              {notes.map((note) => (
                <li key={note.id}>
                  <label className="flex items-start gap-2 rounded-lg border border-slate-200 px-3 py-2 text-sm text-slate-700">
                    <input
                      type="checkbox"
                      data-testid={`apunte-checkbox-${note.id}`}
                      checked={selectedNotes.includes(note.id)}
                      onChange={() => toggleNote(note.id)}
                      className="mt-0.5 h-4 w-4 rounded border-slate-300 text-indigo-600"
                    />
                    <span>
                      <span className="font-medium text-slate-900">{note.title}</span>
                      <span className="ml-2 text-xs text-slate-400">
                        {note.content_length} caracteres
                      </span>
                    </span>
                  </label>
                </li>
              ))}
            </ul>
          )}
        </div>

        <button
          type="button"
          onClick={() => void handleGenerate()}
          disabled={busy}
          className={PRIMARY_BUTTON_CLASSES}
          data-testid={currentKind.testId}
        >
          {busy ? (
            <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" />
          ) : (
            <Sparkles className="h-4 w-4" aria-hidden="true" />
          )}
          Generar material
        </button>
      </form>

      {savedMessage ? (
        <div
          data-testid="material-guardado-ok"
          className="mt-4 flex items-center gap-2 rounded-lg border border-emerald-200 bg-emerald-50 px-3 py-2 text-sm text-emerald-800"
        >
          <CheckCircle2 className="h-4 w-4" aria-hidden="true" />
          <span>{savedMessage}</span>
        </div>
      ) : null}

      {discardMessage ? (
        <div
          data-testid="material-descartado-ok"
          className="mt-4 flex items-center gap-2 rounded-lg border border-amber-200 bg-amber-50 px-3 py-2 text-sm text-amber-800"
        >
          <Trash2 className="h-4 w-4" aria-hidden="true" />
          <span>{discardMessage}</span>
        </div>
      ) : null}

      {generated ? (
        <div className="mt-6 space-y-4">
          <div
            data-testid="confirmacion-generacion"
            className="flex items-center gap-2 rounded-lg border border-indigo-200 bg-indigo-50 px-3 py-2 text-sm text-indigo-800"
          >
            <CheckCircle2 className="h-4 w-4" aria-hidden="true" />
            <span>Material generado. Revísalo antes de guardarlo o descartarlo.</span>
          </div>

          <div
            data-testid="material-generado-preview"
            className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm"
          >
            <div data-testid="material-preview">
              {generated.kind === 'tarjetas' ? (
                <div data-testid="tarjetas-preview">
                  <MaterialContent payload={generated.payload} />
                </div>
              ) : (
                <div data-testid="material-contenido">
                  <MaterialContent payload={generated.payload} />
                </div>
              )}
            </div>
          </div>

          <div className="flex flex-wrap gap-2">
            {generated.status === 'guardado' ? (
              <span className="inline-flex items-center gap-2 rounded-lg border border-emerald-200 bg-emerald-50 px-3 py-2 text-sm font-medium text-emerald-800">
                <CheckCircle2 className="h-4 w-4" aria-hidden="true" />
                Guardado
              </span>
            ) : (
              <button
                type="button"
                onClick={() => void handleSave()}
                disabled={saving}
                className={PRIMARY_BUTTON_CLASSES}
                data-testid="btn-guardar"
              >
                {saving ? (
                  <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" />
                ) : (
                  <Save className="h-4 w-4" aria-hidden="true" />
                )}
                Guardar material
              </button>
            )}
            {generated.status !== 'guardado' ? (
              <button
                type="button"
                onClick={() => void handleDiscard()}
                disabled={discarding}
                className={SECONDARY_BUTTON_CLASSES}
                data-testid="btn-descartar"
              >
                {discarding ? (
                  <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" />
                ) : (
                  <Trash2 className="h-4 w-4" aria-hidden="true" />
                )}
                Descartar material
              </button>
            ) : null}
            <Link to="/material-repaso" className={SECONDARY_BUTTON_CLASSES}>
              <FileText className="h-4 w-4" aria-hidden="true" />
              Ver mi material
            </Link>
          </div>
        </div>
      ) : null}
    </section>
  );
}
