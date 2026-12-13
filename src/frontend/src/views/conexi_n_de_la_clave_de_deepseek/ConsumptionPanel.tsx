import { useCallback, useEffect, useState } from 'react';
import {
  AlertCircle,
  BarChart3,
  Link2Off,
  Loader2,
  RefreshCw,
} from 'lucide-react';
import { Link } from 'react-router-dom';

import {
  errorStatus,
  extractDetail,
  SECONDARY_BUTTON_CLASSES,
} from '../acceso_perfil_de_estudio_y_administraci_n_de_cuentas/utils';
import { getConsumption, type Consumption } from './moduleApi';

const currency = new Intl.NumberFormat('es', {
  style: 'currency',
  currency: 'USD',
});

interface ConsumptionPanelProps {
  hasKey: boolean;
}

export default function ConsumptionPanel({ hasKey }: ConsumptionPanelProps) {
  const [data, setData] = useState<Consumption | null>(null);
  const [loading, setLoading] = useState(false);
  const [empty, setEmpty] = useState(true);
  const [error, setError] = useState('');

  const load = useCallback(async () => {
    if (!hasKey) {
      setData(null);
      setEmpty(true);
      setError('');
      return;
    }
    setLoading(true);
    setError('');
    try {
      const result = await getConsumption();
      setData(result);
      setEmpty(false);
    } catch (consumptionError) {
      const statusCode = errorStatus(consumptionError);
      setData(null);
      if (statusCode === 404) {
        setEmpty(true);
      } else if (statusCode === 502) {
        setEmpty(false);
        setError('No se pudo consultar el consumo en este momento.');
      } else {
        setEmpty(false);
        setError(
          extractDetail(consumptionError, 'No se pudo consultar el consumo'),
        );
      }
    } finally {
      setLoading(false);
    }
  }, [hasKey]);

  useEffect(() => {
    void load();
  }, [load]);

  return (
    <section
      data-testid="consumo-panel"
      className="mt-6 rounded-2xl border border-slate-200 bg-white p-6 shadow-sm"
    >
      <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
        <div className="flex items-center gap-2">
          <BarChart3 className="h-5 w-5 text-indigo-600" aria-hidden="true" />
          <h2 className="text-lg font-semibold text-slate-900">
            Consumo de la API key
          </h2>
        </div>
        <button
          type="button"
          onClick={() => void load()}
          disabled={loading || !hasKey}
          className={SECONDARY_BUTTON_CLASSES}
          data-testid="consumo-refresh"
        >
          {loading ? (
            <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" />
          ) : (
            <RefreshCw className="h-4 w-4" aria-hidden="true" />
          )}
          Consultar consumo
        </button>
      </div>

      {loading ? (
        <p className="flex items-center gap-2 text-sm text-slate-500">
          <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" />
          Consultando consumo…
        </p>
      ) : null}

      {error ? (
        <div
          data-testid="consumption-error"
          role="alert"
          className="flex items-start gap-2 rounded-lg border border-rose-200 bg-rose-50 px-3 py-2 text-sm text-rose-700"
        >
          <AlertCircle className="mt-0.5 h-4 w-4" aria-hidden="true" />
          <span>{error}</span>
        </div>
      ) : null}

      {!loading && !error && empty ? (
        <div
          data-testid="consumption-empty"
          className="flex flex-col items-start gap-2 rounded-lg border border-dashed border-slate-300 bg-slate-50 px-4 py-6 text-sm text-slate-600"
        >
          <p className="flex items-center gap-2 font-medium text-slate-700">
            <Link2Off className="h-4 w-4" aria-hidden="true" />
            Todavía no hay consumo asociado a tu clave.
          </p>
          <p>Registrá una API key para empezar a medir tu gasto directo.</p>
          <Link
            to="/perfil/clave-deepseek"
            className="font-semibold text-indigo-600 underline"
          >
            Registrar una clave
          </Link>
        </div>
      ) : null}

      {!loading && !error && data ? (
        <div className="space-y-3">
          {data.message ? (
            <p
              data-testid="consumption-note"
              className="rounded-lg bg-amber-50 px-3 py-2 text-sm text-amber-800"
            >
              {data.message}
            </p>
          ) : null}
          <table
            data-testid="consumption-table"
            className="w-full border-collapse text-sm"
          >
            <thead>
              <tr className="border-b border-slate-200 text-left text-xs uppercase tracking-wide text-slate-500">
                <th className="py-2 pr-3">Periodo</th>
                <th className="py-2 pr-3">Tokens usados</th>
                <th className="py-2 pr-3">Costo (USD)</th>
                <th className="py-2">Clave</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td className="py-3 pr-3 font-medium text-slate-900">{data.period}</td>
                <td className="py-3 pr-3 text-slate-700">{data.tokens_used}</td>
                <td className="py-3 pr-3 text-slate-700">
                  {currency.format(data.cost_usd)}
                </td>
                <td className="py-3 text-slate-500">•••• {data.key_fingerprint}</td>
              </tr>
            </tbody>
          </table>
        </div>
      ) : null}
    </section>
  );
}
