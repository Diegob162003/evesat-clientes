// Servicio de autenticación: habla con /api/auth del backend Flask
// y guarda la sesión (JWT + datos del usuario) en el navegador.
const API_URL = (import.meta.env.VITE_API_URL ?? "http://localhost:5000").replace(/\/$/, "");

const TOKEN_KEY = "evesat_token";
const USUARIO_KEY = "evesat_usuario";

export type Usuario = {
  id: number;
  nombre: string;
  correo: string;
  rol: string;
};

export type ErroresAuth = Partial<Record<"correo" | "password" | "confirmar", string>>;

export class AuthError extends Error {
  status: number;
  errores: ErroresAuth;
  constructor(status: number, mensaje: string, errores: ErroresAuth = {}) {
    super(mensaje);
    this.status = status;
    this.errores = errores;
  }
}

async function post<T>(path: string, body: unknown): Promise<T> {
  let res: Response;
  try {
    res = await fetch(`${API_URL}${path}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
  } catch {
    throw new AuthError(0, "No se pudo conectar con el servidor.");
  }
  const data = await res.json().catch(() => ({}));
  if (!res.ok)
    throw new AuthError(res.status, data.mensaje ?? "Ocurrió un error.", data.errores ?? {});
  return data as T;
}

// ---------- Sesión guardada en el navegador ----------
// (typeof window) evita errores cuando la página se renderiza en el servidor (SSR).
export const sesion = {
  getToken: () => (typeof window === "undefined" ? null : localStorage.getItem(TOKEN_KEY)),
  getUsuario: (): Usuario | null => {
    if (typeof window === "undefined") return null;
    try {
      return JSON.parse(localStorage.getItem(USUARIO_KEY) ?? "null");
    } catch {
      return null;
    }
  },
  guardar: (token: string, usuario: Usuario) => {
    localStorage.setItem(TOKEN_KEY, token);
    localStorage.setItem(USUARIO_KEY, JSON.stringify(usuario));
  },
  cerrar: () => {
    localStorage.removeItem(TOKEN_KEY);
    localStorage.removeItem(USUARIO_KEY);
  },
};

// ---------- Llamadas a la API ----------
export const authApi = {
  async login(correo: string, password: string) {
    const data = await post<{ token: string; usuario: Usuario }>("/api/auth/login", {
      correo,
      password,
    });
    sesion.guardar(data.token, data.usuario);
    return data.usuario;
  },
  recuperar: (correo: string) => post<{ mensaje: string }>("/api/auth/recuperar", { correo }),
  restablecer: (token: string, password: string, confirmar: string) =>
    post<{ mensaje: string }>("/api/auth/restablecer", { token, password, confirmar }),
};