import { useState, type ReactNode } from 'react';
import {
  BookOpen,
  GraduationCap,
  KeyRound,
  Library,
  Loader2,
  LogOut,
  Search,
  ShieldCheck,
  Sparkles,
  UserRound,
} from 'lucide-react';
import { Link, NavLink, Navigate, Outlet, useNavigate } from 'react-router-dom';

import { useAuth } from './AuthContext';
import { SECONDARY_BUTTON_CLASSES } from './utils';

export function LoadingScreen({ label = 'Cargando…' }: { label?: string }) {
  return (
    <div
      data-testid="loading-screen"
      className="flex min-h-[40vh] flex-col items-center justify-center gap-3 text-slate-500"
    >
      <Loader2 className="h-6 w-6 animate-spin text-indigo-500" aria-hidden="true" />
      <p className="text-sm font-medium">{label}</p>
    </div>
  );
}

export function AccessDenied() {
  return (
    <div
      data-testid="access-denied"
      className="mx-auto max-w-lg rounded-xl border border-rose-200 bg-white p-8 text-center shadow-sm"
    >
      <ShieldCheck className="mx-auto h-10 w-10 text-rose-500" aria-hidden="true" />
      <h2 className="mt-4 text-xl font-semibold text-slate-900">Acceso no autorizado</h2>
      <p className="mt-2 text-sm text-slate-600">
        Tu cuenta no tiene permisos para ver esta sección.
      </p>
      <Link
        to="/"
        className="mt-6 inline-flex items-center justify-center rounded-lg bg-indigo-600 px-4 py-2 text-sm font-semibold text-white hover:bg-indigo-700"
      >
        Volver al inicio
      </Link>
    </div>
  );
}

export function LogoutButton() {
  const { logout } = useAuth();
  const navigate = useNavigate();
  const [busy, setBusy] = useState(false);

  const handleLogout = async () => {
    if (busy) {
      return;
    }
    setBusy(true);
    await logout();
    navigate('/login', { state: { message: 'Sesión cerrada' } });
  };

  return (
    <button
      type="button"
      onClick={handleLogout}
      disabled={busy}
      className={SECONDARY_BUTTON_CLASSES}
      data-testid="logout-button"
    >
      <LogOut className="h-4 w-4" aria-hidden="true" />
      {busy ? 'Cerrando…' : 'Cerrar sesión'}
    </button>
  );
}

const navLinkClass = ({ isActive }: { isActive: boolean }) =>
  `inline-flex items-center gap-2 rounded-lg px-3 py-2 text-sm font-medium transition ${
    isActive
      ? 'bg-indigo-50 text-indigo-700'
      : 'text-slate-600 hover:bg-slate-100 hover:text-slate-900'
  }`;

export function ProtectedLayout() {
  const { user, loading } = useAuth();

  if (loading) {
    return (
      <div className="min-h-screen bg-slate-50">
        <LoadingScreen />
      </div>
    );
  }

  if (!user) {
    return <Navigate to="/login" replace />;
  }

  return (
    <div className="min-h-screen bg-slate-50">
      <header className="border-b border-slate-200 bg-white">
        <div className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-4 px-4 py-3">
          <Link to="/" className="flex items-center gap-2 text-lg font-bold text-slate-900">
            <BookOpen className="h-6 w-6 text-indigo-600" aria-hidden="true" />
            ApunteClave
          </Link>
          <nav className="flex flex-wrap items-center gap-1">
            {user.role === 'admin' ? (
              <NavLink to="/admin/cuentas" className={navLinkClass}>
                <ShieldCheck className="h-4 w-4" aria-hidden="true" />
                Administración de cuentas
              </NavLink>
            ) : null}
            <NavLink to="/perfil" className={navLinkClass}>
              <UserRound className="h-4 w-4" aria-hidden="true" />
              Mi perfil
            </NavLink>
            <NavLink
              to="/perfil/clave-deepseek"
              className={navLinkClass}
              data-testid="nav-deepseek-key"
            >
              <KeyRound className="h-4 w-4" aria-hidden="true" />
              Clave DeepSeek
            </NavLink>
            <NavLink to="/espacio" className={navLinkClass}>
              <GraduationCap className="h-4 w-4" aria-hidden="true" />
              Espacio de estudio
            </NavLink>
            <NavLink to="/materias" className={navLinkClass}>
              <Library className="h-4 w-4" aria-hidden="true" />
              Materias
            </NavLink>
            <NavLink
              to="/material-repaso"
              className={navLinkClass}
              data-testid="nav-material-repaso"
            >
              <Sparkles className="h-4 w-4" aria-hidden="true" />
              Material de repaso
            </NavLink>
            <NavLink to="/apuntes/buscar" className={navLinkClass}>
              <Search className="h-4 w-4" aria-hidden="true" />
              Buscar apuntes
            </NavLink>
          </nav>
          <div className="flex items-center gap-3">
            <span className="hidden text-sm text-slate-500 sm:inline">{user.email}</span>
            <LogoutButton />
          </div>
        </div>
      </header>
      <main className="mx-auto max-w-6xl px-4 py-8">
        <Outlet />
      </main>
    </div>
  );
}

export function RequireAdmin({ children }: { children: ReactNode }) {
  const { user, loading } = useAuth();

  if (loading) {
    return <LoadingScreen />;
  }
  if (!user) {
    return <Navigate to="/login" replace />;
  }
  if (user.role !== 'admin') {
    return <AccessDenied />;
  }
  return <>{children}</>;
}
