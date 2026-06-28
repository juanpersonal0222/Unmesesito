import streamlit as st
from supabase import create_client, Client
import datetime
import uuid
import zipfile
import io
import urllib.request

st.set_page_config(
    page_title="Pasaporte del Amor 2026",
    page_icon="🛂",
    layout="centered",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    .main { background-color: #f7f5f0; }
    .stApp { background: radial-gradient(circle, #fbfaf7 0%, #f3efe6 100%); }
    .block-container { max-width: 50rem; padding: 3rem 1.5rem 2rem !important; }



    .passport-card {
        background-color: #1a2a3a; color: #f4d068; padding: 25px;
        border-radius: 15px; border: 3px double #f4d068; text-align: center;
        margin-bottom: 25px; box-shadow: 0px 4px 15px rgba(0,0,0,0.2);
    }
    .passport-title {
        font-family: 'Georgia', serif; font-size: 28px;
        font-weight: bold; letter-spacing: 2px; margin-bottom: 5px;
    }
    .passport-subtitle {
        font-family: 'Courier New', monospace; font-size: 16px;
        text-transform: uppercase; color: #ffffff;
    }
    .welcome-box {
        background-color: #ffffff; padding: 20px; border-radius: 10px;
        border-left: 5px solid #1a2a3a; color: #333333; font-size: 15px;
        line-height: 1.6; box-shadow: 0px 2px 8px rgba(0,0,0,0.05);
        margin-bottom: 25px;
    }
    .big-metric {
        background: linear-gradient(135deg, #1a2a3a 0%, #2c3e50 100%);
        padding: 20px; border-radius: 15px; text-align: center;
        border: 2px solid #f4d068; margin-bottom: 15px;
    }
    .big-metric-label {
        color: #f4d068; font-size: 14px; text-transform: uppercase;
        letter-spacing: 2px; font-family: 'Courier New', monospace;
    }
    .big-metric-value {
        color: #ffffff; font-size: 48px; font-weight: 900;
        font-family: 'Georgia', serif; line-height: 1.2;
    }
    .gallery-img {
        border-radius: 10px; border: 2px solid #1a2a3a;
        object-fit: cover; width: 100%; max-height: 300px;
    }
    .footer-text {
        font-style: italic; text-align: center; color: #555555;
        margin-top: 30px; padding: 15px; border-top: 1px dashed #1a2a3a;
    }
    .permanent-card {
        background: linear-gradient(135deg, #fef9e7 0%, #fdebd0 100%);
        padding: 20px; border-radius: 12px; border-left: 5px solid #f39c12;
        margin-bottom: 20px; box-shadow: 0px 2px 8px rgba(0,0,0,0.08);
    }

    .main .stButton button, .main .stDownloadButton button {
        min-height: 44px !important;
        font-size: 16px !important;
        border-radius: 10px !important;
    }
    .stCheckbox label { font-size: 15px !important; }
    .stTextInput input, .stSelectbox select { font-size: 15px !important; }
    section[data-testid="stSidebar"] .stButton button { width: auto !important; }

    @media (max-width: 1024px) {
        .block-container { padding: 0.8rem 1rem !important; }
    }

    @media (max-width: 768px) {
        .passport-title { font-size: 22px; }
        .passport-card { padding: 18px; }
        .big-metric { padding: 14px; }
        .big-metric-value { font-size: 36px; }
        .welcome-box { font-size: 14px; padding: 15px; }
        .main .stButton button, .main .stDownloadButton button { width: 100% !important; }
    }

    @media (max-width: 480px) {
        .passport-title { font-size: 18px; letter-spacing: 1px; }
        .passport-subtitle { font-size: 13px; }
        .big-metric-value { font-size: 28px; }
        .gallery-img { max-height: 160px; }
    }
</style>
""", unsafe_allow_html=True)

@st.cache_resource
def init_supabase() -> Client:
    return create_client(st.secrets["SUPABASE_URL"], st.secrets["SUPABASE_KEY"])

try:
    supabase = init_supabase()
except Exception as e:
    st.error("Error al conectar con Supabase. Revisa tus st.secrets.")
    st.stop()

def obtener_perfiles():
    return supabase.table("perfiles").select("*").order("nombre").execute().data

def obtener_misiones():
    return supabase.table("misiones").select("*").order("id").execute().data

def obtener_premios():
    return supabase.table("tienda_premios").select("*").order("costo_puntos").execute().data

def obtener_permanentes():
    return supabase.table("misiones_permanentes").select("*").order("id").execute().data

def obtener_registros_permanentes(mision_id=None):
    q = supabase.table("registro_permanentes").select("*")
    if mision_id:
        q = q.eq("mision_id", mision_id)
    return q.order("fecha", desc=True).execute().data

def obtener_galeria():
    return supabase.table("galeria").select("*").order("fecha_subida", desc=True).execute().data

def obtener_canjes():
    return supabase.table("canjes").select("*").order("fecha", desc=True).execute().data

def marcar_mision(mision_id, campo_jugador, estado_nuevo, puntos, jugador_nombre):
    supabase.table("misiones").update({campo_jugador: estado_nuevo}).eq("id", mision_id).execute()
    cambio = puntos if estado_nuevo else -puntos
    perfil = supabase.table("perfiles").select("*").eq("nombre", jugador_nombre).execute().data[0]
    nuevos_actuales = max(0, perfil["puntos_actuales"] + cambio)
    nuevos_totales = perfil["puntos_totales_ganados"]
    if cambio > 0:
        nuevos_totales += cambio
    supabase.table("perfiles").update({
        "puntos_actuales": nuevos_actuales,
        "puntos_totales_ganados": nuevos_totales
    }).eq("nombre", jugador_nombre).execute()
    st.rerun()

def subir_evidencia(mision_id, url):
    supabase.table("misiones").update({"evidencia_url": url}).eq("id", mision_id).execute()
    st.rerun()

def canjear_premio(premio_id, costo, jugador_nombre):
    perfil = supabase.table("perfiles").select("*").eq("nombre", jugador_nombre).execute().data[0]
    if perfil["puntos_actuales"] >= costo:
        nuevos_puntos = perfil["puntos_actuales"] - costo
        supabase.table("perfiles").update({"puntos_actuales": nuevos_puntos}).eq("nombre", jugador_nombre).execute()
        supabase.table("canjes").insert({"premio_id": premio_id, "jugador_nombre": jugador_nombre}).execute()
        st.success(f"{jugador_nombre} canjeó el premio con éxito!")
        st.rerun()
    else:
        st.error("No tienes suficientes puntos para este premio.")

def descargar_galeria_zip():
    fotos = obtener_galeria()
    if not fotos:
        return None
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as zf:
        for f in fotos:
            try:
                resp = urllib.request.urlopen(f["public_url"], timeout=10)
                nombre = f["storage_path"].replace("/", "_")
                zf.writestr(nombre, resp.read())
            except Exception:
                pass
    buffer.seek(0)
    return buffer

def resetear_sistema():
    tbls = ["misiones", "tienda_premios", "perfiles", "registro_permanentes", "galeria"]
    supabase.table("misiones").update({"completada_juan": False, "completada_majo": False, "evidencia_url": None}).neq("id", 0).execute()
    supabase.table("tienda_premios").update({"comprado_por": None}).neq("id", 0).execute()
    supabase.table("perfiles").update({"puntos_actuales": 0, "puntos_totales_ganados": 0}).neq("id", 0).execute()
    supabase.table("registro_permanentes").delete().neq("id", 0).execute()
    supabase.table("galeria").delete().neq("id", 0).execute()
    supabase.table("canjes").delete().neq("id", 0).execute()
    st.rerun()

def registrar_permanente(mision_id, jugador_nombre, puntos_por_vez):
    hoy = datetime.date.today().isoformat()
    existente = supabase.table("registro_permanentes").select("*").eq("mision_id", mision_id).eq("jugador_nombre", jugador_nombre).eq("fecha", hoy).execute().data
    if existente:
        st.warning("Ya registraste esta misión permanente hoy!")
        return
    try:
        supabase.table("registro_permanentes").insert({
            "mision_id": mision_id,
            "jugador_nombre": jugador_nombre,
            "fecha": hoy
        }).execute()
        perfil = supabase.table("perfiles").select("*").eq("nombre", jugador_nombre).execute().data[0]
        supabase.table("perfiles").update({
            "puntos_actuales": perfil["puntos_actuales"] + puntos_por_vez,
            "puntos_totales_ganados": perfil["puntos_totales_ganados"] + puntos_por_vez
        }).eq("nombre", jugador_nombre).execute()
        st.success(f"{jugador_nombre} ganó {puntos_por_vez} puntos!")
        st.rerun()
    except Exception as e:
        st.error("Error al registrar. Quizás ya lo hiciste hoy.")

def otorgar_bonus(mision_id, bonus):
    registros = supabase.table("registro_permanentes").select("*").eq("mision_id", mision_id).execute().data
    conteo = {"Juan Andrés": 0, "María José": 0}
    for r in registros:
        if r["jugador_nombre"] in conteo:
            conteo[r["jugador_nombre"]] += 1
    max_count = max(conteo.values())
    ganadores = [j for j, c in conteo.items() if c == max_count]
    if max_count == 0:
        st.warning("Nadie ha completado esta misión todavía.")
        return
    for ganador in ganadores:
        reparto = bonus // len(ganadores)
        perfil = supabase.table("perfiles").select("*").eq("nombre", ganador).execute().data[0]
        supabase.table("perfiles").update({
            "puntos_actuales": perfil["puntos_actuales"] + reparto,
            "puntos_totales_ganados": perfil["puntos_totales_ganados"] + reparto
        }).eq("nombre", ganador).execute()
        st.success(f"{ganador} ganó {reparto} pts de bonus!")

def subir_foto(bucket, jugador_nombre, descripcion, uploaded_file):
    try:
        file_bytes = uploaded_file.read()
        ext = uploaded_file.name.split(".")[-1] if "." in uploaded_file.name else "jpg"
        folder = jugador_nombre.replace(" ", "_").replace("á", "a").replace("é", "e").replace("í", "i").replace("ó", "o").replace("ú", "u")
        storage_path = f"{folder}/{uuid.uuid4()}.{ext}"
        supabase.storage.from_(bucket).upload(storage_path, file_bytes)
        public_url = supabase.storage.from_(bucket).get_public_url(storage_path)
        supabase.table("galeria").insert({
            "subido_por": jugador_nombre,
            "descripcion": descripcion,
            "storage_path": storage_path,
            "public_url": public_url
        }).execute()
        return public_url
    except Exception as e:
        st.error(f"Error al subir la foto: {e}")
        return None

perfiles = obtener_perfiles()
misiones = obtener_misiones()
premios = obtener_premios()
puntos_dict = {p["nombre"]: p["puntos_actuales"] for p in perfiles}

menu = st.sidebar.radio("Navegación Pasaporte", [
    "🛂 Portada",
    "📅 Misiones",
    "📸 Galería",
    "🛒 Tienda",
    "🎒 Inventario",
    "📑 Contraportada"
])

st.sidebar.markdown("---")
st.sidebar.markdown("**Quién eres?**")
usuario_activo = st.sidebar.selectbox("Perfil:", ["Juan Andrés", "María José"])

hoy = datetime.date.today()

if menu == "🛂 Portada":
    st.markdown("""
        <div class="passport-card">
            <div class="passport-title">PASAPORTE DEL AMOR</div>
            <div class="passport-subtitle">Edición Cumaral 2026</div>
            <br>
            <div style='font-size: 14px; color: #ffffff;'><b>JUGADORES:</b></div>
            <div style='font-size: 16px; font-weight: bold;'>Juan Andrés Rincón Hernández<br>&<br>María José Macías Cuesta</div>
            <br>
            <div style='font-size: 13px; color: #cbd5e0;'><b>VIGENCIA:</b><br>28 Jun — 28 Jul 2026</div>
        </div>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        pts = puntos_dict.get("Juan Andrés", 0)
        st.markdown(f"""
            <div class="big-metric">
                <div class="big-metric-label">Juan Andrés</div>
                <div class="big-metric-value">{pts}</div>
                <div style='color: #f4d068; font-size: 12px;'>PUNTOS</div>
            </div>
        """, unsafe_allow_html=True)
    with col2:
        pts = puntos_dict.get("María José", 0)
        st.markdown(f"""
            <div class="big-metric">
                <div class="big-metric-label">María José</div>
                <div class="big-metric-value">{pts}</div>
                <div style='color: #f4d068; font-size: 12px;'>PUNTOS</div>
            </div>
        """, unsafe_allow_html=True)

    st.markdown("### 📖 BIENVENIDA")
    st.markdown("""
        <div class="welcome-box">
            <b>Bienvenida a la Temporada Cumaral.</b><br><br>
            Mi amor, este es un proyecto que capaz te va a parecer un poco tonto, es poco tiempo pero para mi cada minuto lejos de ti es un martirio. Te amo como no crees y espero siempre con mis acciones te lo demuestre. Durante estos 30 diitas tendremos la misión de que este tiempo aunque estemos lejos lo vamos a pasar muy pero muy lindo.<br><br>
            <ul>
                <li>Cada punto ganado representará tiempo compartido.</li>
                <li>Cada misión completada será una pequeña victoria contra la distancia.</li>
                <li>Cada página escrita será una prueba de que seguimos construyendo nuestra historia incluso cuando no podemos estar en el mismo lugar.</li>
            </ul>
            Al final de esta aventura habrá un campeón, muchas recompensas, un reencuentro y un montón de recuerdos.<br><br>
            <div style='text-align: right; font-weight: bold; font-family: monospace;'>Temporada Cumaral: 28 Junio — 28 Julio 2026</div>
        </div>
    """, unsafe_allow_html=True)

elif menu == "📅 Misiones":
    st.title("📅 Calendario de Desafíos")
    st.write(f"Sesión activa: **{usuario_activo}**")

    tab_diarias, tab_semanales, tab_mensuales, tab_permanentes = st.tabs([
        "📆 Diarias", "🚀 Semanales", "🏆 Mensual", "♻️ Permanentes"
    ])

    with tab_diarias:
        show_all = st.session_state.get("show_locked", False)
        for m in [m for m in misiones if m["frecuencia"] == "Diaria"]:
            fm = datetime.datetime.strptime(m["fecha_desbloqueo"], "%Y-%m-%d").date()
            bloqueada = hoy < fm and not show_all
            badge = "🔒" if bloqueada else ("🔓🛠️" if show_all and hoy < fm else "🔓")
            with st.expander(f"Día {m['dia_numero']}: {m['titulo']} ({m['puntos']} pts) {badge}"):
                if bloqueada:
                    st.warning(f"Se desbloquea el: {m['fecha_desbloqueo']}")
                else:
                    st.markdown(f"**{m['descripcion']}**")
                    c1, c2 = st.columns(2)
                    with c1:
                        jv = st.checkbox("Juan Andrés", value=m["completada_juan"], key=f"j_{m['id']}")
                        if jv != m["completada_juan"]:
                            marcar_mision(m["id"], "completada_juan", jv, m["puntos"], "Juan Andrés")
                    with c2:
                        mv = st.checkbox("María José", value=m["completada_majo"], key=f"m_{m['id']}")
                        if mv != m["completada_majo"]:
                            marcar_mision(m["id"], "completada_majo", mv, m["puntos"], "María José")
                    st.markdown("---")
                    ev_file = st.file_uploader("Subir evidencia (foto)", type=["png","jpg","jpeg","gif","mp4"], key=f"ev_{m['id']}")
                    if ev_file:
                        url = subir_foto("galeria", usuario_activo, f"Evidencia: {m['titulo']}", ev_file)
                        if url:
                            subir_evidencia(m["id"], url)

    with tab_semanales:
        show_all = st.session_state.get("show_locked", False)
        for m in [m for m in misiones if m["frecuencia"] == "Semanal"]:
            fm = datetime.datetime.strptime(m["fecha_desbloqueo"], "%Y-%m-%d").date()
            bloqueada = hoy < fm and not show_all
            badge = "🔒" if bloqueada else ("🔓🛠️" if show_all and hoy < fm else "🔓")
            with st.expander(f"Semana {m['dia_numero']}: {m['titulo']} ({m['puntos']} pts) {badge}"):
                if bloqueada:
                    st.warning(f"Desbloquea el: {m['fecha_desbloqueo']}")
                else:
                    st.markdown(f"**{m['descripcion']}**")
                    c1, c2 = st.columns(2)
                    with c1:
                        jv = st.checkbox("Juan Andrés", value=m["completada_juan"], key=f"js_{m['id']}")
                        if jv != m["completada_juan"]:
                            marcar_mision(m["id"], "completada_juan", jv, m["puntos"], "Juan Andrés")
                    with c2:
                        mv = st.checkbox("María José", value=m["completada_majo"], key=f"ms_{m['id']}")
                        if mv != m["completada_majo"]:
                            marcar_mision(m["id"], "completada_majo", mv, m["puntos"], "María José")

    with tab_mensuales:
        for m in [m for m in misiones if m["frecuencia"] == "Mensual"]:
            st.info(f"🏆 **Gran Desafío:** {m['titulo']} ({m['puntos']} pts)")
            st.write(m["descripcion"])
            c1, c2 = st.columns(2)
            with c1:
                jv = st.checkbox("Juan Andrés", value=m["completada_juan"], key=f"jm_{m['id']}")
                if jv != m["completada_juan"]:
                    marcar_mision(m["id"], "completada_juan", jv, m["puntos"], "Juan Andrés")
            with c2:
                mv = st.checkbox("María José", value=m["completada_majo"], key=f"mm_{m['id']}")
                if mv != m["completada_majo"]:
                    marcar_mision(m["id"], "completada_majo", mv, m["puntos"], "María José")

    with tab_permanentes:
        st.markdown("""
            <div style='background: #fef9e7; padding: 15px; border-radius: 10px; border-left: 5px solid #f39c12; margin-bottom: 20px;'>
            <b>♻️ Misiones Permanentes</b><br>
            Estas misiones se pueden completar <b>todos los días</b>. Cada vez que las hagas, sumas puntos.
            Al final del mes, quien más veces las haya completado recibe un <b>BONUS EXTRA</b>.
            </div>
        """, unsafe_allow_html=True)

        permanentes = obtener_permanentes()
        for mp in permanentes:
            registros = supabase.table("registro_permanentes").select("*").eq("mision_id", mp["id"]).execute().data
            conteo = {"Juan Andrés": 0, "María José": 0}
            for r in registros:
                if r["jugador_nombre"] in conteo:
                    conteo[r["jugador_nombre"]] += 1
            ganador_parcial = max(conteo, key=conteo.get) if max(conteo.values()) > 0 else None

            st.markdown(f"""
                <div class="permanent-card">
                    <div style='font-size: 18px; font-weight: bold;'>{mp['titulo']}</div>
                    <div style='color: #555; font-size: 14px;'>{mp['descripcion']}</div>
                    <div style='margin-top: 10px;'>
                        <span style='background: #f39c12; color: white; padding: 3px 10px; border-radius: 15px; font-size: 13px;'>{mp['puntos_por_vez']} pts/vez</span>
                        <span style='background: #2c3e50; color: #f4d068; padding: 3px 10px; border-radius: 15px; font-size: 13px; margin-left: 5px;'>Bonus: {mp['bonus_fin_mes']} pts</span>
                    </div>
                </div>
            """, unsafe_allow_html=True)

            col_a, col_b = st.columns(2)
            with col_a:
                st.metric("Juan Andrés", f"{conteo['Juan Andrés']} veces")
                if st.button(f"Registrar hoy", key=f"perm_j_{mp['id']}"):
                    registrar_permanente(mp["id"], "Juan Andrés", mp["puntos_por_vez"])
            with col_b:
                st.metric("María José", f"{conteo['María José']} veces")
                if st.button(f"Registrar hoy", key=f"perm_m_{mp['id']}"):
                    registrar_permanente(mp["id"], "María José", mp["puntos_por_vez"])

            if ganador_parcial:
                st.info(f"Lleva ganando: **{ganador_parcial}** ({max(conteo.values())} vs {min(conteo.values())})")
            else:
                st.info("Nadie ha registrado todavía esta misión permanente.")

            if hoy >= datetime.date(2026, 7, 28):
                if st.button(f"Otorgar Bonus ({mp['bonus_fin_mes']} pts)", key=f"bonus_{mp['id']}"):
                    otorgar_bonus(mp["id"], mp["bonus_fin_mes"])

            st.markdown("---")

elif menu == "📸 Galería":
    st.title("📸 Galería de Recuerdos")
    st.markdown("Sube fotos de sus momentos, misiones cumplidas y capturen todo.")

    with st.expander("Subir foto a la galería"):
        foto = st.file_uploader("Selecciona una foto", type=["png", "jpg", "jpeg", "gif"], key="gal_subir")
        desc = st.text_input("Descripción (opcional):")
        if foto and st.button("Subir a Galería"):
            subir_foto("galeria", usuario_activo, desc, foto)

    st.markdown("---")
    fotos = obtener_galeria()
    if not fotos:
        st.info("Todavía no hay fotos en la galería. Sube la primera!")
    else:
        zip_data = descargar_galeria_zip()
        if zip_data:
            st.download_button(
                label="Descargar todas las fotos (ZIP)",
                data=zip_data,
                file_name="galeria_pasaporte_amor_2026.zip",
                mime="application/zip",
                use_container_width=True
            )
        st.markdown("---")
        n_cols = 2 if len(fotos) < 4 else 3
        cols = st.columns(n_cols)
        for i, f in enumerate(fotos):
            with cols[i % n_cols]:
                st.image(f["public_url"], use_container_width=True)
                st.caption(f"Subido por: {f['subido_por']} | {f['descripcion']}")
                st.markdown(f"<small style='color:#999;'>{f['fecha_subida'][:10]}</small>", unsafe_allow_html=True)

elif menu == "🛒 Tienda":
    st.title("🛒 Tienda de Recompensas")
    st.markdown(f"Tus puntos: **{puntos_dict.get(usuario_activo, 0)} pts**")

    canjes = obtener_canjes()
    for p in premios:
        with st.container():
            st.markdown(f"### {p['nombre_premio']} — `{p['costo_puntos']} pts`")
            st.write(p["descripcion"])
            canjes_p = [c for c in canjes if c["premio_id"] == p["id"]]
            if canjes_p:
                veces_juan = len([c for c in canjes_p if c["jugador_nombre"] == "Juan Andrés"])
                veces_majo = len([c for c in canjes_p if c["jugador_nombre"] == "María José"])
                detalle = []
                if veces_juan: detalle.append(f"Juan: {veces_juan}")
                if veces_majo: detalle.append(f"Majo: {veces_majo}")
                st.info(f"Canjeado {' | '.join(detalle)} vez/veces")
            if st.button(f"Canjear ({p['costo_puntos']} pts)", key=f"premio_{p['id']}"):
                canjear_premio(p["id"], p["costo_puntos"], usuario_activo)
            st.markdown("---")

elif menu == "🎒 Inventario":
    st.title("🎒 Inventario de Canjes")
    canjes = obtener_canjes()

    if not canjes:
        st.info("Todavía no han canjeado ningún premio.")
    else:
        for jugador in ["Juan Andrés", "María José"]:
            canjes_jugador = [c for c in canjes if c["jugador_nombre"] == jugador]
            if canjes_jugador:
                st.markdown(f"### {jugador}")
                for premio_id in set(c["premio_id"] for c in canjes_jugador):
                    p = next((pr for pr in premios if pr["id"] == premio_id), None)
                    if p:
                        veces = len([c for c in canjes_jugador if c["premio_id"] == premio_id])
                        st.success(f"**{p['nombre_premio']}** x{veces} — {p['costo_puntos']} pts c/u")
                        st.caption(p["descripcion"])
                st.markdown("---")

elif menu == "📑 Contraportada":
    st.markdown("""
        <div class="passport-card" style="background-color: #2c3e50;">
            <div class="passport-title" style="color: #ffffff;">FIN DE LA TEMPORADA CUMARAL</div>
            <p>Espacio reservado para la fotografía final del reencuentro</p>
        </div>
    """, unsafe_allow_html=True)

    st.markdown("### ✍️ REGISTRO DE FIRMAS")
    st.write("**Jugador 1:** Juan Andrés Rincón Hernández")
    st.write("**Jugador 2:** María José Macías Cuesta")
    st.write("**Reencuentro:** Julio 2026")

    st.markdown("""
        <div class="footer-text">
            "La distancia no es el tiempo que estamos separados, sino todo lo que somos capaces de compartir mientras no podemos abrazarnos."
        </div>
    """, unsafe_allow_html=True)

st.sidebar.markdown("<br><br>", unsafe_allow_html=True)
with st.sidebar.expander("🛠️ Dev"):
    pwd = st.text_input("Contraseña:", type="password", key="dev_pwd")
    if pwd == "1234" or st.session_state.get("dev_mode"):
        st.session_state.dev_mode = True
        st.warning("Modo desarrollador activo")
        st.checkbox("Ver misiones bloqueadas", key="show_locked")
        c1, c2 = st.columns(2)
        with c1:
            if st.button("Puntos infinitos", type="primary"):
                supabase.table("perfiles").update({"puntos_actuales": 9999, "puntos_totales_ganados": 9999}).neq("id", 0).execute()
                st.success("9999 pts a cada uno!")
                st.rerun()
        with c2:
            if st.button("Salir modo dev"):
                st.session_state.dev_mode = False
                st.session_state.show_locked = False
                st.rerun()
        if st.button("RESET COMPLETO", type="secondary"):
            resetear_sistema()
