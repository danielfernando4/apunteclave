import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom';

import { AuthProvider, useAuth } from './views/acceso_perfil_de_estudio_y_administraci_n_de_cuentas/AuthContext';
import AccesoAdminCuentasPage from './views/acceso_perfil_de_estudio_y_administraci_n_de_cuentas/AdminCuentasView';
import AccesoEspacioPage from './views/acceso_perfil_de_estudio_y_administraci_n_de_cuentas/EspacioEstudioView';
import AccesoLoginPage from './views/acceso_perfil_de_estudio_y_administraci_n_de_cuentas/LoginView';
import AccesoPerfilPage from './views/acceso_perfil_de_estudio_y_administraci_n_de_cuentas/PerfilView';
import {
  LoadingScreen,
  ProtectedLayout as AccesoProtectedLayout,
  RequireAdmin as AccesoRequireAdmin,
} from './views/acceso_perfil_de_estudio_y_administraci_n_de_cuentas/ProtectedLayout';
import AccesoRegisterPage from './views/acceso_perfil_de_estudio_y_administraci_n_de_cuentas/RegisterView';
import AccesoSetupPage from './views/acceso_perfil_de_estudio_y_administraci_n_de_cuentas/SetupView';
import MateriasApuntesBuscarPage from './views/materias_y_apuntes_de_estudio/BuscarApuntesView';
import MateriasApuntesApuntesPage from './views/materias_y_apuntes_de_estudio/ApuntesView';
import MateriasApuntesMateriasPage from './views/materias_y_apuntes_de_estudio/MateriasView';
import ConexionDeepSeekKeyPage from './views/conexi_n_de_la_clave_de_deepseek/DeepSeekKeyView';
import GenerarMaterialPage from './views/generaci_n_de_material_de_repaso_con_ia/GenerarMaterialView';
import MaterialDetallePage from './views/generaci_n_de_material_de_repaso_con_ia/MaterialDetalleView';
import MaterialRepasoPage from './views/generaci_n_de_material_de_repaso_con_ia/MaterialRepasoView';

function HomeRedirect() {
  const { user, loading } = useAuth();
  if (loading) {
    return <LoadingScreen />;
  }
  if (!user) {
    return <Navigate to="/login" replace />;
  }
  return <Navigate to={user.role === 'admin' ? '/admin/cuentas' : '/perfil'} replace />;
}

function AppRoutes() {
  return (
    <Routes>
      <Route path="/setup" element={<AccesoSetupPage />} />
      <Route path="/login" element={<AccesoLoginPage />} />
      <Route path="/registro" element={<AccesoRegisterPage />} />
      <Route element={<AccesoProtectedLayout />}>
        <Route path="/perfil" element={<AccesoPerfilPage />} />
        <Route path="/espacio" element={<AccesoEspacioPage />} />
        <Route path="/materias" element={<MateriasApuntesMateriasPage />} />
        <Route
          path="/materias/:materiaId/apuntes"
          element={<MateriasApuntesApuntesPage />}
        />
        <Route path="/apuntes/buscar" element={<MateriasApuntesBuscarPage />} />
        <Route
          path="/perfil/clave-deepseek"
          element={<ConexionDeepSeekKeyPage />}
        />
        <Route path="/material-repaso" element={<MaterialRepasoPage />} />
        <Route path="/material-repaso/generar" element={<GenerarMaterialPage />} />
        <Route
          path="/material-repaso/:materialId"
          element={<MaterialDetallePage />}
        />
        <Route
          path="/admin/cuentas"
          element={
            <AccesoRequireAdmin>
              <AccesoAdminCuentasPage />
            </AccesoRequireAdmin>
          }
        />
      </Route>
      <Route path="/" element={<HomeRedirect />} />
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}

export default function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <AppRoutes />
      </AuthProvider>
    </BrowserRouter>
  );
}
