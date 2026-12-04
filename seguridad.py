import os
import json
import requests
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from firebase_admin import auth

# ---------- Configuración (variables de entorno de Render) ----------
# Aquí van los NOMBRES de las variables, nunca sus valores.
LLM_API_KEY = os.getenv("LLM_API_KEY")
LLM_MODEL = os.getenv("LLM_MODEL", "openai/gpt-oss-20b")
LLM_URL = os.getenv("LLM_URL", "https://api.groq.com/openai/v1/chat/completions")

TELEGRAM_BOT_TOKEN = (os.getenv("TELEGRAM_BOT_TOKEN") or "").strip()
TELEGRAM_CHAT_ID = (os.getenv("TELEGRAM_CHAT_ID") or "").strip()

_eventos = None
_alertas = None
_usuarios = None

EVENTOS_GRAVES = {
    "usuario_no_registrado", "correo_no_coincide",
    "uid_no_coincide", "intento_bloqueado", "token_invalido"
}

# Textos sencillos para que la IA entienda el evento y lo explique sin tecnicismos
DESCRIPCIONES = {
    "login_fallido": "Alguien intentó entrar con una contraseña incorrecta",
    "usuario_no_registrado": "Alguien intentó entrar con una cuenta que no está dada de alta en la tienda",
    "correo_no_coincide": "Los datos de una cuenta no coinciden con los registrados",
    "uid_no_coincide": "Los datos de una cuenta no coinciden con los registrados",
    "intento_bloqueado": "Una cuenta bloqueada intentó entrar",
    "token_invalido": "Alguien intentó entrar con datos no válidos",
    "ip_nueva": "Alguien entró desde un lugar o una red que no se había usado antes",
    "prueba": "Mensaje de prueba del sistema",
}


def ahora():
    return datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")


def _corto(texto, limite=180):
    texto = str(texto or "").strip()
    return texto if len(texto) <= limite else texto[:limite].rstrip() + "..."


# ---------- Análisis con IA ----------
def analizar_con_ia(evento: dict, historial: list) -> dict:
    evento_legible = {
        "que_paso": DESCRIPCIONES.get(evento.get("tipo"), "Actividad de acceso poco común"),
        "cuenta": evento.get("correo"),
        "detalle": evento.get("detalle"),
        "fecha": evento.get("fecha"),
    }
    historial_legible = [
        {"que_paso": DESCRIPCIONES.get(h.get("tipo"), h.get("tipo")), "fecha": h.get("fecha")}
        for h in historial
    ]

    prompt = (
        "Eres el asistente de una tiendita pequeña. Le vas a explicar un aviso de acceso "
        "a su dueño, que NO sabe de computación ni de seguridad.\n"
        "Reglas:\n"
        "- Español sencillo y neutro, como si hablaras con alguien que no sabe de tecnología.\n"
        "- No uses palabras técnicas (nada de fuerza bruta, IP, MFA, token, logs, credenciales, "
        "anomalías, políticas, autenticación).\n"
        "- No exageres ni alarmes. No inventes nada que no esté en los datos.\n"
        "- Usa riesgo bajo si pasó pocas veces y pudo ser un error; medio si se repite; "
        "alto solo si hay muchos intentos seguidos o algo claramente raro.\n"
        "Responde SOLO un JSON con estas llaves:\n"
        "nivel_riesgo (bajo, medio, alto o critico),\n"
        "motivo (máximo 20 palabras: qué pasó, dicho de forma simple),\n"
        "recomendacion (máximo 20 palabras, UNA sola acción simple. Ejemplos: "
        "'No hace falta hacer nada por ahora.', 'Conviene estar pendiente de esta cuenta.', "
        "'Conviene bloquear esta cuenta desde el panel.').\n\n"
        f"AVISO: {json.dumps(evento_legible, default=str, ensure_ascii=False)}\n"
        f"AVISOS ANTERIORES DE ESA CUENTA: {json.dumps(historial_legible, default=str, ensure_ascii=False)}"
    )
    try:
        r = requests.post(
            LLM_URL,
            headers={"Authorization": f"Bearer {LLM_API_KEY}"},
            json={
                "model": LLM_MODEL,
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0
            },
            timeout=30
        )
        if r.status_code != 200:
            print(f"Error IA {r.status_code}: {r.text[:300]}")
            r.raise_for_status()

        texto = r.json()["choices"][0]["message"]["content"]
        texto = texto.replace("```json", "").replace("```", "").strip()
        resultado = json.loads(texto)

        if resultado.get("nivel_riesgo") not in ("bajo", "medio", "alto", "critico"):
            resultado["nivel_riesgo"] = "medio"
        resultado["motivo"] = _corto(resultado.get("motivo"))
        resultado["recomendacion"] = _corto(resultado.get("recomendacion"))
        return resultado

    except Exception as e:
        print(f"Error al analizar con IA: {type(e).__name__}: {e}")
        return {
            "nivel_riesgo": "medio",
            "motivo": DESCRIPCIONES.get(evento.get("tipo"), "Hubo actividad poco común en una cuenta."),
            "recomendacion": "Conviene revisar este aviso en el panel."
        }


# ---------- Telegram ----------
def enviar_telegram(texto: str):
    """Devuelve (True, 'ok') o (False, motivo)."""
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        faltan = [n for n, v in (("TELEGRAM_BOT_TOKEN", TELEGRAM_BOT_TOKEN),
                                 ("TELEGRAM_CHAT_ID", TELEGRAM_CHAT_ID)) if not v]
        motivo = f"Faltan o están vacías: {', '.join(faltan)}"
        print(f"Telegram no configurado. {motivo}")
        return False, motivo
    try:
        r = requests.post(
            f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage",
            json={"chat_id": TELEGRAM_CHAT_ID, "text": texto},
            timeout=15
        )
        if r.status_code != 200:
            motivo = f"Telegram respondió {r.status_code}: {r.text[:200]}"
            print(motivo)
            return False, motivo
        return True, "ok"
    except Exception as e:
        motivo = f"{type(e).__name__}: {e}"
        print(f"Error Telegram: {motivo}")
        return False, motivo


# ---------- Eventos y alertas en MongoDB ----------
def procesar_evento_sospechoso(evento: dict):
    historial = list(
        _eventos.find({"correo": evento.get("correo")}, {"_id": 0})
        .sort("fecha", -1).limit(10)
    )
    analisis = analizar_con_ia(evento, historial)

    alerta = {
        "fecha": ahora(),
        "evento": evento,
        "nivel_riesgo": analisis.get("nivel_riesgo", "medio"),
        "motivo": analisis.get("motivo", ""),
        "recomendacion": analisis.get("recomendacion", ""),
        "estado": "pendiente"
    }
    _alertas.insert_one(alerta)

    riesgo = {"bajo": "bajo", "medio": "medio", "alto": "alto", "critico": "crítico"}.get(
        str(alerta["nivel_riesgo"]), "medio")

    enviar_telegram(
        f"⚠️ Aviso de seguridad (riesgo {riesgo})\n\n"
        f"Qué pasó: {alerta['motivo']}\n"
        f"Cuenta: {evento.get('correo')}\n\n"
        f"Qué hacer: {alerta['recomendacion']}\n\n"
        f"Tú decides: puedes bloquear la cuenta desde la sección Seguridad del panel."
    )


COOLDOWN_MIN = 2
TIPOS_SIN_CONTAR = ["login_exitoso", "usuario_bloqueado", "usuario_desbloqueado"]


def reportar_evento(background: BackgroundTasks, tipo: str, correo: str, ip: str, detalle: str = ""):
    """Guarda el evento y, si es sospechoso, lo manda a analizar en segundo plano."""
    correo = (correo or "desconocido").lower()
    evento = {"tipo": tipo, "correo": correo, "ip": ip, "detalle": detalle, "fecha": ahora()}
    evento_alerta = dict(evento)
    sospechoso = tipo in EVENTOS_GRAVES

    if tipo == "login_exitoso":
        ya_entro = _eventos.find_one({"correo": correo, "tipo": "login_exitoso"})
        misma_ip = _eventos.find_one({"correo": correo, "tipo": "login_exitoso", "ip": ip})
        if ya_entro and not misma_ip:
            evento_alerta["tipo"] = "ip_nueva"
            evento_alerta["detalle"] = "Inicio de sesión desde una IP no vista antes"
            sospechoso = True

    _eventos.insert_one(dict(evento))

    # Muchos fallos en pocos minutos desde el mismo correo o IP
    if tipo not in TIPOS_SIN_CONTAR:
        desde = (datetime.utcnow() - timedelta(minutes=COOLDOWN_MIN)).strftime("%Y-%m-%d %H:%M:%S")
        fallos = _eventos.count_documents({
            "tipo": {"$nin": TIPOS_SIN_CONTAR},
            "fecha": {"$gte": desde},
            "$or": [{"correo": correo}, {"ip": ip}]
        })
        if fallos >= 3:
            sospechoso = True
            evento_alerta["detalle"] = f"{detalle} ({fallos} fallos en {COOLDOWN_MIN} min)"

    print(f"[SEGURIDAD] evento={tipo} correo={correo} ip={ip} sospechoso={sospechoso}")

    if not sospechoso:
        return

    # Evita avisar una y otra vez por lo mismo
    desde_alerta = (datetime.utcnow() - timedelta(minutes=COOLDOWN_MIN)).strftime("%Y-%m-%d %H:%M:%S")
    if _alertas.find_one({
        "evento.correo": correo,
        "evento.tipo": evento_alerta["tipo"],
        "fecha": {"$gte": desde_alerta}
    }):
        print("[SEGURIDAD] alerta omitida: ya hay una reciente")
        return

    background.add_task(procesar_evento_sospechoso, evento_alerta)


def usuario_bloqueado(correo: str) -> bool:
    u = _usuarios.find_one({"correo": (correo or "").lower()}, {"bloqueado": 1})
    return bool(u and u.get("bloqueado"))


# ---------- Endpoints para el panel ----------
def crear_router(eventos_col, alertas_col, usuarios_col, verificar_encargado):
    global _eventos, _alertas, _usuarios
    _eventos, _alertas, _usuarios = eventos_col, alertas_col, usuarios_col

    router = APIRouter(prefix="/seguridad", tags=["Seguridad"])

    @router.get("/alertas")
    def listar_alertas(limite: int = 100, token_data: dict = Depends(verificar_encargado)):
        docs = _alertas.find().sort("fecha", -1).limit(limite)
        salida = []
        for d in docs:
            d["_id"] = str(d["_id"])
            salida.append(d)
        return salida

    @router.get("/usuarios")
    def listar_usuarios(token_data: dict = Depends(verificar_encargado)):
        return [
            {"nombre": u.get("nombre"), "correo": u.get("correo"),
             "rol": u.get("rol"), "bloqueado": bool(u.get("bloqueado"))}
            for u in _usuarios.find()
        ]

    def _cambiar_bloqueo(correo: str, bloquear: bool, admin: dict):
        correo = correo.lower()
        if bloquear and correo == (admin.get("correo") or "").lower():
            raise HTTPException(status_code=400, detail="No puedes bloquearte a ti mismo.")

        usuario = _usuarios.find_one({"correo": correo})
        if not usuario:
            raise HTTPException(status_code=404, detail="Usuario no encontrado.")

        _usuarios.update_one({"correo": correo}, {"$set": {
            "bloqueado": bloquear,
            "bloqueado_por": admin.get("correo") if bloquear else None,
            "fecha_bloqueo": ahora() if bloquear else None
        }})

        # También en Firebase: deshabilita la cuenta y cierra sesiones activas
        uid = usuario.get("firebase_uid")
        if uid:
            try:
                auth.update_user(uid, disabled=bloquear)
                if bloquear:
                    auth.revoke_refresh_tokens(uid)
            except Exception as e:
                print(f"Aviso Firebase: {e}")

        _eventos.insert_one({
            "tipo": "usuario_bloqueado" if bloquear else "usuario_desbloqueado",
            "correo": correo, "ip": "", "detalle": f"Por {admin.get('correo')}", "fecha": ahora()
        })

    @router.post("/usuarios/{correo}/bloquear")
    def bloquear(correo: str, token_data: dict = Depends(verificar_encargado)):
        _cambiar_bloqueo(correo, True, token_data)
        return {"status": "success", "message": f"Usuario {correo} bloqueado."}

    @router.post("/usuarios/{correo}/desbloquear")
    def desbloquear(correo: str, token_data: dict = Depends(verificar_encargado)):
        _cambiar_bloqueo(correo, False, token_data)
        return {"status": "success", "message": f"Usuario {correo} desbloqueado."}

    @router.post("/alertas/{alerta_id}/resolver")
    def resolver_alerta(alerta_id: str, token_data: dict = Depends(verificar_encargado)):
        from bson import ObjectId
        try:
            oid = ObjectId(alerta_id)
        except Exception:
            raise HTTPException(status_code=400, detail="ID de alerta inválido.")
        _alertas.update_one({"_id": oid}, {"$set": {"estado": "revisada"}})
        return {"status": "success"}

    @router.post("/probar")
    def probar(token_data: dict = Depends(verificar_encargado)):
        """Prueba la IA y Telegram sin necesidad de un evento real."""
        analisis = analizar_con_ia(
            {"tipo": "prueba", "correo": "prueba@ejemplo.com", "ip": "0.0.0.0",
             "detalle": "Evento de prueba"},
            []
        )
        ok, detalle = enviar_telegram(
            f"⚠️ Aviso de seguridad (prueba)\n\n"
            f"Qué pasó: {analisis.get('motivo')}\n\n"
            f"Qué hacer: {analisis.get('recomendacion')}"
        )
        return {**analisis, "telegram_enviado": ok, "telegram_detalle": detalle}

    return router