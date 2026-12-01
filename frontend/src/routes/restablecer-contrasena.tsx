import { createFileRoute, Link, useNavigate } from "@tanstack/react-router";
import { useState } from "react";
import { Eye, EyeOff } from "lucide-react";
import { Logo } from "@/components/Logo";
import { authApi, AuthError } from "@/lib/api/auth";

// Página a la que llega el usuario desde el enlace del correo:
//   /restablecer-contrasena?token=<JWT de recuperación>
export const Route = createFileRoute("/restablecer-contrasena")({
  validateSearch: (search: Record<string, unknown>) => ({
    token: typeof search.token === "string" ? search.token : "",
  }),
  component: RestablecerPage,
});

const inputClass =
  "mt-2 w-full rounded-sm border border-gold/25 bg-black/60 px-3 py-2.5 pr-10 text-sm text-ivory outline-none focus:border-gold";
const errorClass = "mt-1 text-xs text-destructive";

function RestablecerPage() {
  const { token } = Route.useSearch();
  const navigate = useNavigate();
  const [password, setPassword] = useState("");
  const [confirmar, setConfirmar] = useState("");
  const [show, setShow] = useState(false);
  const [errores, setErrores] = useState<{ password?: string; confirmar?: string }>({});
  const [errorGeneral, setErrorGeneral] = useState<string | null>(
    token ? null : "El enlace no es válido.",
  );
  const [exito, setExito] = useState<string | null>(null);
  const [guardando, setGuardando] = useState(false);

  // Mismas reglas que el backend: mínimo 8 caracteres, con letras y números.
  function validar() {
    const e: typeof errores = {};
    if (password.length < 8) e.password = "La contraseña debe tener mínimo 8 caracteres.";
    else if (!/[A-Za-z]/.test(password) || !/\d/.test(password))
      e.password = "La contraseña debe tener al menos una letra y un número.";
    if (password !== confirmar) e.confirmar = "Las contraseñas no coinciden.";
    setErrores(e);
    return Object.keys(e).length === 0;
  }

  async function onSubmit(e: React.FormEvent) {
    e.preventDefault();
    setErrorGeneral(null);
    if (!validar()) return;
    setGuardando(true);
    try {
      const r = await authApi.restablecer(token, password, confirmar);
      setExito(r.mensaje);
    } catch (err) {
      if (err instanceof AuthError) {
        setErrores(err.errores);
        setErrorGeneral(err.message);
      } else {
        setErrorGeneral("Ocurrió un error inesperado.");
      }
    } finally {
      setGuardando(false);
    }
  }

  return (
    <div className="flex min-h-screen items-center justify-center bg-background px-4">
      <div className="w-full max-w-md rounded-xl border border-gold/30 bg-[#0d0d0d]/95 p-10 shadow-[0_25px_60px_-20px_rgba(212,175,106,0.35)]">
        <Link to="/" className="mb-6 flex flex-col items-center gap-3">
          <Logo className="h-20 w-20" />
          <p className="serif text-2xl tracking-[0.35em] text-gold">EVESAT</p>
        </Link>
        <h2 className="mb-6 text-center serif text-lg text-gold">NUEVA CONTRASEÑA</h2>

        {exito ? (
          <div className="space-y-6 text-center">
            <p className="text-sm text-beige/80">{exito}</p>
            <button
              onClick={() => navigate({ to: "/login" })}
              className="w-full rounded-sm bg-gradient-to-b from-gold to-[#b8924d] py-2.5 text-xs tracking-[0.3em] text-ink hover:from-gold-soft"
            >
              IR AL LOGIN
            </button>
          </div>
        ) : (
          <form className="space-y-5" onSubmit={onSubmit} noValidate>
            {errorGeneral && (
              <p className="rounded-sm border border-destructive/40 bg-destructive/10 px-3 py-2 text-center text-xs text-destructive">
                {errorGeneral}
              </p>
            )}
            <div>
              <label className="text-[10px] tracking-[0.3em] text-beige/70">NUEVA CONTRASEÑA</label>
              <div className="relative">
                <input
                  type={show ? "text" : "password"}
                  autoComplete="new-password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  className={inputClass}
                />
                <button
                  type="button"
                  onClick={() => setShow((s) => !s)}
                  className="absolute right-2 top-1/2 mt-1 -translate-y-1/2 text-beige/60 hover:text-gold"
                >
                  {show ? <EyeOff className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
                </button>
              </div>
              {errores.password && <p className={errorClass}>{errores.password}</p>}
            </div>
            <div>
              <label className="text-[10px] tracking-[0.3em] text-beige/70">
                CONFIRMAR CONTRASEÑA
              </label>
              <input
                type={show ? "text" : "password"}
                autoComplete="new-password"
                value={confirmar}
                onChange={(e) => setConfirmar(e.target.value)}
                className={inputClass}
              />
              {errores.confirmar && <p className={errorClass}>{errores.confirmar}</p>}
            </div>
            <p className="text-[11px] text-beige/50">
              Mínimo 8 caracteres, con al menos una letra y un número.
            </p>
            <div className="flex items-center justify-between pt-2">
              <Link
                to="/login"
                className="flex-1 rounded-sm border border-gold/30 py-2.5 text-center text-xs tracking-[0.3em] text-beige/70 hover:border-gold hover:text-gold"
              >
                CANCELAR
              </Link>
              <button
                type="submit"
                disabled={guardando || !token}
                className="ml-3 flex-1 rounded-sm bg-gradient-to-b from-gold to-[#b8924d] py-2.5 text-xs tracking-[0.3em] text-ink hover:from-gold-soft disabled:opacity-60"
              >
                {guardando ? "GUARDANDO..." : "GUARDAR"}
              </button>
            </div>
          </form>
        )}
      </div>
    </div>
  );
}