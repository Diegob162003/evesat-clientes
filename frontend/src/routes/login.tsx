import { createFileRoute, Link, useNavigate } from "@tanstack/react-router";
import { useEffect, useState } from "react";
import { Eye, EyeOff } from "lucide-react";
import { Logo } from "@/components/Logo";
import { authApi, AuthError, sesion } from "@/lib/api/auth";

export const Route = createFileRoute("/login")({
  component: LoginPage,
});

const CORREO_REGEX = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

const inputClass =
  "mt-2 w-full rounded-sm border border-gold/25 bg-black/60 px-3 py-2.5 text-sm text-ivory outline-none focus:border-gold";
const errorClass = "mt-1 text-xs text-destructive";

function LoginPage() {
  const [show, setShow] = useState(false);
  const navigate = useNavigate();
  const [correo, setCorreo] = useState("");
  const [password, setPassword] = useState("");
  const [errores, setErrores] = useState<{ correo?: string; password?: string }>({});
  const [errorGeneral, setErrorGeneral] = useState<string | null>(null);
  const [cargando, setCargando] = useState(false);
  const [showRecover, setShowRecover] = useState(false);

  // Si ya hay sesión abierta, se va directo al dashboard.
  useEffect(() => {
    if (sesion.getToken()) navigate({ to: "/dashboard" });
  }, [navigate]);

  // Validación en el navegador (el backend vuelve a validar todo).
  function validar() {
    const e: typeof errores = {};
    if (!correo.trim()) e.correo = "El correo es obligatorio.";
    else if (!CORREO_REGEX.test(correo.trim())) e.correo = "Ingresa un correo válido.";
    if (!password) e.password = "La contraseña es obligatoria.";
    setErrores(e);
    return Object.keys(e).length === 0;
  }

  async function onSubmit(e: React.FormEvent) {
    e.preventDefault();
    setErrorGeneral(null);
    if (!validar()) return;

    setCargando(true);
    try {
      await authApi.login(correo.trim(), password);
      navigate({ to: "/dashboard" });
    } catch (err) {
      if (err instanceof AuthError) {
        setErrores(err.errores);
        setErrorGeneral(err.message);
      } else {
        setErrorGeneral("Ocurrió un error inesperado.");
      }
    } finally {
      setCargando(false);
    }
  }

  return (
    <div
      className="flex min-h-screen items-center justify-center bg-background px-4"
      style={{
        backgroundImage:
          "linear-gradient(rgba(0,0,0,0.88),rgba(0,0,0,0.96)),url('https://images.unsplash.com/photo-1519741497674-611481863552?w=1800&q=70')",
        backgroundSize: "cover",
        backgroundPosition: "center",
      }}
    >
      <div className="w-full max-w-md rounded-xl border border-gold/30 bg-[#0d0d0d]/95 p-10 shadow-[0_25px_60px_-20px_rgba(212,175,106,0.35)] backdrop-blur">
        <Link to="/" className="mb-8 flex flex-col items-center gap-3">
          <Logo className="h-24 w-24" />
          <p className="serif text-2xl tracking-[0.35em] text-gold">EVESAT</p>
          <p className="text-[10px] tracking-[0.4em] text-beige/60">
            HAZLO SIMPLE · HAZLO IMPECABLE
          </p>
        </Link>

        <form className="space-y-5" onSubmit={onSubmit} noValidate>
          {errorGeneral && (
            <p className="rounded-sm border border-destructive/40 bg-destructive/10 px-3 py-2 text-center text-xs text-destructive">
              {errorGeneral}
            </p>
          )}
          <div>
            <label className="text-[10px] tracking-[0.3em] text-beige/70">CORREO</label>
            <input
              type="email"
              autoComplete="username"
              value={correo}
              onChange={(e) => setCorreo(e.target.value)} // guarda y actualiza el correo mientras se escribe
              className={inputClass}
            />
            {errores.correo && <p className={errorClass}>{errores.correo}</p>}
          </div>
          <div>
            <label className="text-[10px] tracking-[0.3em] text-beige/70">CONTRASEÑA</label>
            <div className="relative">
              <input
                type={show ? "text" : "password"}
                autoComplete="current-password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                className={`${inputClass} pr-10`}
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
          <div className="text-right">
            <button
              type="button"
              onClick={() => setShowRecover(true)}
              className="text-[10px] tracking-[0.2em] text-beige/60 hover:text-gold"
            >
              ¿OLVIDASTE TU CONTRASEÑA?
            </button>
          </div>
          <div className="flex items-center justify-between pt-2">
            <Link
              to="/"
              className="flex-1 rounded-sm border border-gold/30 py-2.5 text-center text-xs tracking-[0.3em] text-beige/70 hover:border-gold hover:text-gold"
            >
              CANCELAR
            </Link>
            <button
              type="submit"
              disabled={cargando}
              className="ml-3 flex-1 rounded-sm bg-gradient-to-b from-gold to-[#b8924d] py-2.5 text-xs tracking-[0.3em] text-ink hover:from-gold-soft disabled:opacity-60"
            >
              {cargando ? "INGRESANDO..." : "INGRESAR"}
            </button>
          </div>
        </form>
      </div>

      {/* El modal va fuera de la tarjeta: el backdrop-blur de la tarjeta lo dejaba encerrado en ella */}
      {showRecover && <RecuperarModal onClose={() => setShowRecover(false)} />}
    </div>
  );
}

// Ventana para pedir el correo de recuperación de contraseña
function RecuperarModal({ onClose }: { onClose: () => void }) {
  const [correo, setCorreo] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [mensaje, setMensaje] = useState<string | null>(null);
  const [enviando, setEnviando] = useState(false);

  async function onSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError(null);
    if (!CORREO_REGEX.test(correo.trim())) {
      setError("Ingresa un correo válido.");
      return;
    }
    setEnviando(true);
    try {
      const r = await authApi.recuperar(correo.trim());
      setMensaje(r.mensaje);
    } catch (err) {
      setError(
        err instanceof AuthError ? (err.errores.correo ?? err.message) : "Ocurrió un error.",
      );
    } finally {
      setEnviando(false);
    }
  }

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/80 px-4">
      <div className="w-full max-w-sm rounded-xl border border-gold/30 bg-[#0d0d0d] p-8">
        <h2 className="mb-2 text-center serif text-lg text-gold">RECUPERAR CONTRASEÑA</h2>

        {mensaje ? (
          <>
            <p className="mb-6 text-center text-sm text-beige/80">{mensaje}</p>
            <button
              type="button"
              onClick={onClose}
              className="w-full rounded-sm bg-gradient-to-b from-gold to-[#b8924d] py-2.5 text-xs tracking-[0.3em] text-ink hover:from-gold-soft"
            >
              ENTENDIDO
            </button>
          </>
        ) : (
          <>
            <p className="mb-6 text-center text-xs text-beige/60">
              Ingresa tu correo y te enviaremos instrucciones
            </p>
            <form onSubmit={onSubmit} noValidate>
              <label className="text-[10px] tracking-[0.3em] text-beige/70">CORREO</label>
              <input
                type="email"
                value={correo}
                onChange={(e) => setCorreo(e.target.value)}
                className={inputClass}
              />
              {error && <p className={errorClass}>{error}</p>}
              <div className="mt-6 flex items-center justify-between">
                <button
                  type="button"
                  onClick={onClose}
                  className="flex-1 rounded-sm border border-gold/30 py-2.5 text-center text-xs tracking-[0.3em] text-beige/70 hover:border-gold hover:text-gold"
                >
                  CANCELAR
                </button>
                <button
                  type="submit"
                  disabled={enviando}
                  className="ml-3 flex-1 rounded-sm bg-gradient-to-b from-gold to-[#b8924d] py-2.5 text-xs tracking-[0.3em] text-ink hover:from-gold-soft disabled:opacity-60"
                >
                  {enviando ? "ENVIANDO..." : "ENVIAR"}
                </button>
              </div>
            </form>
          </>
        )}
      </div>
    </div>
  );
}