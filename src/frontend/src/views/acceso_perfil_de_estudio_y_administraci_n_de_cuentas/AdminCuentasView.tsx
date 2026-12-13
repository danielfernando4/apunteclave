import { useCallback, useEffect, useRef, useState } from 'react';
import {
  AlertCircle,
  CheckCircle2,
  Eye,
  Loader2,
  ShieldCheck,
  Trash2,
  UserCheck,
  UserX,
} from 'lucide-react';

import type { Account } from '@/api/types';

import {
  approveAccount,
  cancelAccount,
  deleteAccount,
  getAccount,
  listAccounts,
} from './moduleApi';
import {
  STATUS_BADGE_CLASSES,
  SECONDARY_BUTTON_CLASSES,
  extractDetail,
  formatDate,
  statusLabel,
} from './utils';

const SMALL_BUTTON =
  'inline-flex items-center justify-center gap-1 rounded-lg border px-2.5 py-1.5 text-xs font-medium transition focus:outline-none focus:ring-2 disabled:cursor-not-allowed disabled:opacity-50';

// Los botones por fila exponen selectores dinámicos; los flujos E2E de referencia
// usan approve-estudiante1@example.com y cancel-estudiante1@example.com.

export default function AdminCuentasView() {
  const [accounts, setAccounts] = useState<Account[]>([]);
  const [loading, setLoading] = useState(true);
  const [listError, setListError] = useState('');
  const [busyId, setBusyId] = useState<number | null>(null);
  const [approveError, setApproveError] = useState('');
  const [cancelError, setCancelError] = useState('');
  const [deleteError, setDeleteError] = useState('');
  const [successMessage, setSuccessMessage] = useState('');
  const [detail, setDetail] = useState<Account | null>(null);
  const [detailError, setDetailError] = useState('');
  const [confirmTarget, setConfirmTarget] = useState<Account | null>(null);
  const requestSeq = useRef(0);

  const fetchAccounts = useCallback(async () => {
    const seq = ++requestSeq.current;
    setLoading(true);
    try {
      const data = await listAccounts();
      if (seq === requestSeq.current) {
        setAccounts(data);
        setListError('');
      }
    } catch (error) {
      if (seq === requestSeq.current) {
        setListError(extractDetail(error, 'No se pudieron cargar las cuentas'));
      }
    } finally {
      if (seq === requestSeq.current) {
        setLoading(false);
      }
    }
  }, []);

  useEffect(() => {
    void fetchAccounts();
  }, [fetchAccounts]);

  const handleApprove = async (account: Account) => {
    if (busyId !== null) {
      return;
    }
    setBusyId(account.id);
    setApproveError('');
    setSuccessMessage('');
    try {
      await approveAccount(account.id);
      await fetchAccounts();
    } catch (error) {
      const statusCode = (error as { status?: number }).status;
      if (statusCode === 404) {
        setApproveError('La cuenta no fue encontrada');
      } else if (statusCode === 409) {
        setApproveError(
          'La cuenta no es aprobable en su estado actual',
        );
      } else if (statusCode === 403) {
        setApproveError('No tenés permisos para aprobar esta cuenta');
      } else {
        setApproveError(
          extractDetail(error, 'No se pudo aprobar la cuenta en su estado actual'),
        );
      }
    } finally {
      setBusyId(null);
    }
  };

  const handleCancel = async (account: Account) => {
    if (busyId !== null) {
      return;
    }
    setBusyId(account.id);
    setCancelError('');
    setSuccessMessage('');
    try {
      await cancelAccount(account.id);
      await fetchAccounts();
    } catch (error) {
      const statusCode = (error as { status?: number }).status;
      if (statusCode === 404) {
        setCancelError('La cuenta no fue encontrada');
      } else if (statusCode === 409) {
        setCancelError(
          'La cuenta no es cancelable en su estado actual',
        );
      } else if (statusCode === 403) {
        setCancelError('No tenés permisos para cancelar esta cuenta');
      } else {
        setCancelError(
          extractDetail(error, 'No se pudo cancelar la cuenta en su estado actual'),
        );
      }
    } finally {
      setBusyId(null);
    }
  };

  const handleDelete = async () => {
    if (!confirmTarget || busyId !== null) {
      return;
    }
    const target = confirmTarget;
    setBusyId(target.id);
    setDeleteError('');
    try {
      await deleteAccount(target.id);
      setConfirmTarget(null);
      setSuccessMessage('Cuenta eliminada correctamente');
      await fetchAccounts();
    } catch (error) {
      const statusCode = (error as { status?: number }).status;
      if (statusCode === 404) {
        setDeleteError('La cuenta no fue encontrada');
      } else if (statusCode === 409) {
        setDeleteError('La cuenta ya fue eliminada');
      } else if (statusCode === 403) {
        setDeleteError('No tenés permisos para eliminar esta cuenta');
      } else {
        setDeleteError(extractDetail(error, 'No se pudo eliminar la cuenta'));
      }
    } finally {
      setBusyId(null);
    }
  };

  const handleDetail = async (account: Account) => {
    setDetailError('');
    try {
      const result = await getAccount(account.id);
      setDetail(result);
    } catch (error) {
      const statusCode = (error as { status?: number }).status;
      setDetail(null);
      if (statusCode === 404) {
        setDetailError('La cuenta no fue encontrada');
      } else {
        setDetailError(extractDetail(error, 'No se pudo cargar el detalle de la cuenta'));
      }
    }
  };

  return (
    <section data-testid="admin-accounts-page" className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="flex items-center gap-3">
          <span className="flex h-11 w-11 items-center justify-center rounded-xl bg-indigo-50 text-indigo-600">
            <ShieldCheck className="h-6 w-6" aria-hidden="true" />
          </span>
          <div>
            <h1
              data-testid="admin-cuentas-title"
              className="text-xl font-bold text-slate-900"
            >
              Administración de cuentas
            </h1>
            <p className="text-sm text-slate-500">
              Revisá, aprobá, cancelá o eliminá cuentas de estudiante.
            </p>
          </div>
        </div>
        <button
          type="button"
          onClick={() => void fetchAccounts()}
          className={SECONDARY_BUTTON_CLASSES}
          data-testid="refresh-accounts"
        >
          Actualizar lista
        </button>
      </div>

      {successMessage ? (
        <div
          data-testid="mensaje-eliminada"
          className="flex items-center gap-2 rounded-lg border border-emerald-200 bg-emerald-50 px-3 py-2 text-sm text-emerald-800"
        >
          <CheckCircle2 className="h-4 w-4" aria-hidden="true" />
          <span>{successMessage}</span>
        </div>
      ) : null}

      {listError ? (
        <div
          data-testid="cuentas-error"
          role="alert"
          className="flex items-start gap-2 rounded-lg border border-rose-200 bg-rose-50 px-3 py-2 text-sm text-rose-700"
        >
          <AlertCircle className="mt-0.5 h-4 w-4" aria-hidden="true" />
          <span>{listError}</span>
        </div>
      ) : null}

      {approveError ? (
        <div
          data-testid="aprobar-error"
          role="alert"
          className="flex items-start gap-2 rounded-lg border border-rose-200 bg-rose-50 px-3 py-2 text-sm text-rose-700"
        >
          <AlertCircle className="mt-0.5 h-4 w-4" aria-hidden="true" />
          <span>{approveError}</span>
        </div>
      ) : null}

      {cancelError ? (
        <div
          data-testid="cancelar-error"
          role="alert"
          className="flex items-start gap-2 rounded-lg border border-rose-200 bg-rose-50 px-3 py-2 text-sm text-rose-700"
        >
          <AlertCircle className="mt-0.5 h-4 w-4" aria-hidden="true" />
          <span>{cancelError}</span>
        </div>
      ) : null}

      {!confirmTarget && deleteError ? (
        <div
          data-testid="error-eliminar"
          role="alert"
          className="flex items-start gap-2 rounded-lg border border-rose-200 bg-rose-50 px-3 py-2 text-sm text-rose-700"
        >
          <AlertCircle className="mt-0.5 h-4 w-4" aria-hidden="true" />
          <span>{deleteError}</span>
        </div>
      ) : null}

      <div className="overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-sm">
        <div className="overflow-x-auto">
          <table data-testid="cuentas-table" className="min-w-full divide-y divide-slate-200 text-left text-sm">
            <thead className="bg-slate-50 text-xs uppercase tracking-wide text-slate-500">
              <tr>
                <th className="px-4 py-3 font-semibold">Correo</th>
                <th className="px-4 py-3 font-semibold">Nombre</th>
                <th className="px-4 py-3 font-semibold">Estado</th>
                <th className="px-4 py-3 font-semibold">Fecha</th>
                <th className="px-4 py-3 text-right font-semibold">Acciones</th>
              </tr>
            </thead>
            <tbody data-testid="cuentas-list" className="divide-y divide-slate-100">
              {loading ? (
                <tr>
                  <td colSpan={5} className="px-4 py-10 text-center text-slate-500">
                    <span className="inline-flex items-center gap-2">
                      <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" />
                      Cargando cuentas…
                    </span>
                  </td>
                </tr>
              ) : accounts.length === 0 ? (
                <tr>
                  <td
                    colSpan={5}
                    data-testid="cuentas-empty"
                    className="px-4 py-10 text-center text-slate-500"
                  >
                    No hay cuentas de estudiante registradas.
                  </td>
                </tr>
              ) : (
                accounts.map((account) => {
                  const canApprove = account.status === 'pending';
                  const canCancel = account.status === 'pending' || account.status === 'approved';
                  const isBusy = busyId === account.id;
                  return (
                    <tr
                      key={account.id}
                      data-testid={`account-row-${account.email}`}
                      className="hover:bg-slate-50"
                    >
                      <td className="px-4 py-3 font-medium text-slate-800">{account.email}</td>
                      <td className="px-4 py-3 text-slate-600">
                        {account.full_name ?? '—'}
                      </td>
                      <td className="px-4 py-3">
                        <span
                          data-testid={`estado-${account.id}`}
                          className={`inline-flex rounded-full px-2.5 py-1 text-xs font-semibold ${STATUS_BADGE_CLASSES[account.status]}`}
                        >
                          {statusLabel(account.status)}
                        </span>
                      </td>
                      <td className="px-4 py-3 text-slate-500">
                        {formatDate(account.created_at)}
                      </td>
                      <td className="px-4 py-3">
                        <div className="flex flex-wrap items-center justify-end gap-2">
                          <button
                            type="button"
                            data-testid={`approve-${account.email}`}
                            onClick={() => void handleApprove(account)}
                            disabled={!canApprove || isBusy}
                            className={`${SMALL_BUTTON} border-emerald-200 bg-emerald-50 text-emerald-700 hover:bg-emerald-100`}
                          >
                            <span data-testid={`btn-aprobar-${account.id}`} aria-hidden="true" />
                            <UserCheck className="h-3.5 w-3.5" aria-hidden="true" />
                            Aprobar
                          </button>
                          <button
                            type="button"
                            data-testid={`cancel-${account.email}`}
                            onClick={() => void handleCancel(account)}
                            disabled={!canCancel || isBusy}
                            className={`${SMALL_BUTTON} border-amber-200 bg-amber-50 text-amber-700 hover:bg-amber-100`}
                          >
                            <span data-testid={`btn-cancelar-${account.id}`} aria-hidden="true" />
                            <UserX className="h-3.5 w-3.5" aria-hidden="true" />
                            Cancelar
                          </button>
                          <button
                            type="button"
                            data-testid={`btn-detalle-${account.id}`}
                            onClick={() => void handleDetail(account)}
                            className={`${SMALL_BUTTON} border-slate-200 bg-white text-slate-700 hover:bg-slate-50`}
                          >
                            <Eye className="h-3.5 w-3.5" aria-hidden="true" />
                            Detalle
                          </button>
                          <button
                            type="button"
                            data-testid={`btn-eliminar-${account.id}`}
                            onClick={() => {
                              setDeleteError('');
                              setConfirmTarget(account);
                            }}
                            disabled={account.status === 'deleted' || isBusy}
                            className={`${SMALL_BUTTON} border-rose-200 bg-rose-50 text-rose-700 hover:bg-rose-100`}
                          >
                            <Trash2 className="h-3.5 w-3.5" aria-hidden="true" />
                            Eliminar
                          </button>
                        </div>
                      </td>
                    </tr>
                  );
                })
              )}
            </tbody>
          </table>
        </div>
      </div>

      {detailError ? (
        <div
          data-testid="error-cuenta-no-encontrada"
          role="alert"
          className="flex items-start gap-2 rounded-lg border border-rose-200 bg-rose-50 px-3 py-2 text-sm text-rose-700"
        >
          <AlertCircle className="mt-0.5 h-4 w-4" aria-hidden="true" />
          <span>{detailError}</span>
        </div>
      ) : null}

      {detail ? (
        <section
          data-testid="cuenta-detalle"
          className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm"
        >
          <h2 className="text-sm font-semibold uppercase tracking-wide text-slate-500">
            Detalle de la cuenta
          </h2>
          <dl className="mt-3 grid gap-3 text-sm sm:grid-cols-2">
            <div>
              <dt className="text-slate-500">Correo</dt>
              <dd className="font-medium text-slate-800">{detail.email}</dd>
            </div>
            <div>
              <dt className="text-slate-500">Nombre</dt>
              <dd className="font-medium text-slate-800">{detail.full_name ?? '—'}</dd>
            </div>
            <div>
              <dt className="text-slate-500">Estado</dt>
              <dd className="font-medium text-slate-800">{statusLabel(detail.status)}</dd>
            </div>
            <div>
              <dt className="text-slate-500">Creada</dt>
              <dd className="font-medium text-slate-800">{formatDate(detail.created_at)}</dd>
            </div>
          </dl>
          <h3 className="mt-5 text-xs font-semibold uppercase tracking-wide text-slate-500">
            Historial de estados
          </h3>
          <ul className="mt-2 space-y-2 text-sm text-slate-600">
            {detail.status_history.length > 0 ? (
              detail.status_history.map((entry) => (
                <li key={entry.id} className="rounded-lg border border-slate-200 px-3 py-2">
                  {statusLabel(entry.previous_status)} → {statusLabel(entry.new_status)} ·{' '}
                  {formatDate(entry.changed_at)}
                </li>
              ))
            ) : (
              <li className="text-slate-500">Sin cambios de estado registrados.</li>
            )}
          </ul>
        </section>
      ) : null}

      {confirmTarget ? (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/50 px-4">
          <div
            role="dialog"
            aria-modal="true"
            aria-labelledby="delete-dialog-title"
            className="w-full max-w-md rounded-2xl border border-slate-200 bg-white p-6 shadow-xl"
          >
            <div className="flex items-center gap-2 text-rose-600">
              <Trash2 className="h-5 w-5" aria-hidden="true" />
              <h2 id="delete-dialog-title" className="text-lg font-semibold text-slate-900">
                Eliminar cuenta
              </h2>
            </div>
            <p className="mt-3 text-sm text-slate-600">
              Vas a eliminar la cuenta <strong>{confirmTarget.email}</strong>. El acceso se
              revocará de inmediato y el contenido asociado se retirará.
            </p>
            {deleteError ? (
              <div
                data-testid="error-eliminar"
                role="alert"
                className="mt-4 flex items-start gap-2 rounded-lg border border-rose-200 bg-rose-50 px-3 py-2 text-sm text-rose-700"
              >
                <AlertCircle className="mt-0.5 h-4 w-4" aria-hidden="true" />
                <span>{deleteError}</span>
              </div>
            ) : null}
            <div className="mt-6 flex justify-end gap-3">
              <button
                type="button"
                onClick={() => setConfirmTarget(null)}
                className={SECONDARY_BUTTON_CLASSES}
                disabled={busyId !== null}
              >
                Cancelar
              </button>
              <button
                type="button"
                data-testid="confirmar-eliminar"
                onClick={() => void handleDelete()}
                disabled={busyId !== null}
                className="inline-flex items-center justify-center gap-2 rounded-lg bg-rose-600 px-4 py-2 text-sm font-semibold text-white hover:bg-rose-700 disabled:cursor-not-allowed disabled:opacity-60"
              >
                {busyId !== null ? (
                  <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" />
                ) : (
                  <Trash2 className="h-4 w-4" aria-hidden="true" />
                )}
                Eliminar cuenta
              </button>
            </div>
          </div>
        </div>
      ) : null}
    </section>
  );
}
