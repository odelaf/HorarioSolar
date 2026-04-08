import streamlit as st
import requests
import pandas as pd
from datetime import datetime, timedelta

# Configuración de la página
st.set_page_config(
    page_title="Horario Solar y Bienestar Circadiano",
    page_icon="☀️",
    layout="wide"
)

# Estado de sesión para compartir datos entre pestañas
if "solar_data" not in st.session_state:
    st.session_state.solar_data = None
if "city_name" not in st.session_state:
    st.session_state.city_name = None

# ──────────────────────────────────────────────────────────────
# FUNCIONES AUXILIARES
# ──────────────────────────────────────────────────────────────
def get_coordinates(city: str):
    """Obtiene latitud y longitud usando la API de geocodificación de Open-Meteo."""
    url = "https://geocoding-api.open-meteo.com/v1/search"
    params = {"name": city, "count": 1, "language": "es", "format": "json"}
    try:
        resp = requests.get(url, params=params, timeout=10)
        resp.raise_for_status()
        data = resp.json()
        if data.get("results"):
            loc = data["results"][0]
            return loc["latitude"], loc["longitude"], loc["name"]
        return None
    except Exception as e:
        st.error(f"❌ Error al buscar la ciudad: {e}")
        return None

def get_solar_times(lat: float, lon: float):
    """Obtiene amanecer, atardecer y duración del día."""
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": lat,
        "longitude": lon,
        "daily": ["sunrise", "sunset", "daylight_duration"],
        "timezone": "auto",
        "forecast_days": 1
    }
    try:
        resp = requests.get(url, params=params, timeout=10)
        resp.raise_for_status()
        daily = resp.json()["daily"]
        
        sunrise = datetime.fromisoformat(daily["sunrise"][0])
        sunset = datetime.fromisoformat(daily["sunset"][0])
        daylight_sec = daily["daylight_duration"][0]
        solar_noon = sunrise + timedelta(seconds=daylight_sec / 2)
        
        return {
            "sunrise": sunrise,
            "sunset": sunset,
            "solar_noon": solar_noon,
            "daylight_hours": daylight_sec / 3600
        }
    except Exception as e:
        st.error(f"❌ Error al obtener datos solares: {e}")
        return None

def fmt(dt: datetime) -> str:
    return dt.strftime("%H:%M") if dt else "--:--"

# ──────────────────────────────────────────────────────────────
# INTERFAZ
# ──────────────────────────────────────────────────────────────
st.title("☀️ Horario Solar y Bienestar Circadiano")
st.markdown("Consulta el ciclo solar de tu ciudad y descubre cómo sincronizar tu rutina diaria con tu biología.")

tab_solar, tab_circadian = st.tabs(["🌍 Horario Solar por Ciudad", "🧠 Ciclos Circadianos y Rutina"])

# ══════════════════════════════════════════════════════════════
# PESTAÑA 1: HORARIO SOLAR
# ══════════════════════════════════════════════════════════════
with tab_solar:
    st.header("Consulta de Horario Solar")
    city_input = st.text_input("Escribe el nombre de tu ciudad:", value=st.session_state.city_name or "Madrid")
    
    if st.button("🔍 Consultar", use_container_width=True):
        with st.spinner("Obteniendo coordenadas y datos solares..."):
            coords = get_coordinates(city_input.strip())
            if coords:
                lat, lon, city_name = coords
                solar = get_solar_times(lat, lon)
                
                if solar:
                    st.session_state.solar_data = solar
                    st.session_state.city_name = city_name
                    
                    st.success(f"✅ Datos obtenidos para **{city_name}**")
                    
                    col1, col2, col3, col4 = st.columns(4)
                    col1.metric("🌅 Amanecer", fmt(solar["sunrise"]))
                    col2.metric("☀️ Mediodía Solar", fmt(solar["solar_noon"]))
                    col3.metric("🌇 Atardecer", fmt(solar["sunset"]))
                    col4.metric("⏱️ Duración del día", f"{solar['daylight_hours']:.1f} h")
                    
                    st.info("💡 *El mediodía solar es el momento en que el sol alcanza su punto más alto en el cielo. No siempre coincide con las 12:00 del reloj civil.*")
                else:
                    st.warning("No se pudieron obtener los datos solares para esta ubicación.")
            else:
                st.warning("Ciudad no encontrada. Intenta con el nombre oficial o añade el país (ej: 'Valencia, España').")

# ══════════════════════════════════════════════════════════════
# PESTAÑA 2: CICLOS CIRCADIANOS
# ══════════════════════════════════════════════════════════════
with tab_circadian:
    st.header("🧠 Los Ciclos Circadianos y tu Bienestar")
    
    st.markdown("""
    ### ¿Qué son los ritmos circadianos?
    Los ritmos circadianos son oscilaciones biológicas de aproximadamente **24 horas** que regulan funciones vitales como el sueño, la temperatura corporal, la digestión, la producción hormonal y el rendimiento cognitivo. 
    Están controlados por el **núcleo supraquiasmático (SCN)**, un pequeño grupo de neuronas en el hipotálamo que actúa como el reloj maestro del cuerpo.
    
    ### ¿Cómo se sincronizan?
    El principal **zeitgeber** (sincronizador externo) es la **luz natural**. Al detectar luz azul por la mañana, la retina envía señales al SCN para:
    - Suprimir la producción de **melatonina** (hormona del sueño)
    - Elevar el **cortisol matutino** (promueve el estado de alerta)
    - Regular la temperatura y el metabolismo
    
    Por la noche, la ausencia de luz permite que la melatonina aumente, preparando al cuerpo para el descanso. La exposición irregular a luz artificial, horarios desalineados o falta de luz solar diurna pueden generar **desincronización circadiana**, vinculada a fatiga crónica, alteraciones metabólicas y bajo rendimiento cognitivo.
    """)

    st.divider()
    
    st.subheader("📅 Rutina Diaria Indicativa (Alineada al Ciclo Solar)")
    st.caption("Esta guía es orientativa. Ajusta los horarios según tu realidad, preferencias y estado de salud.")

    # Obtener datos solares o usar valores de referencia
    sd = st.session_state.solar_data
    sr = sd["sunrise"] if sd and sd["sunrise"] else datetime(2024, 4, 9, 7, 0)
    ss = sd["sunset"] if sd and sd["sunset"] else datetime(2024, 4, 9, 19, 30)
    sn = sd["solar_noon"] if sd and sd["solar_noon"] else datetime(2024, 4, 9, 13, 15)

    routine = [
        {
            "Fase del día": "Despertar y Luz Matutina",
            "Ventana Solar": f"30-60 min tras el amanecer ({fmt(sr + timedelta(minutes=30))} - {fmt(sr + timedelta(minutes=90))})",
            "Actividad Recomendada": "Exposición a luz natural (sin gafas de sol), hidratación, movimiento ligero",
            "Base Fisiológica": "Señal de 'inicio de día' al SCN. Suprime melatonina residual, eleva cortisol natural y ajusta el reloj para un sueño nocturno óptimo."
        },
        {
            "Fase del día": "Pico de Alerta y Rendimiento",
            "Ventana Solar": f"Mañana hasta ~1h antes del mediodía solar ({fmt(sr + timedelta(minutes=120))} - {fmt(sn - timedelta(minutes=60))})",
            "Actividad Recomendada": "Tareas cognitivas exigentes, trabajo profundo, ejercicio moderado-intenso",
            "Base Fisiológica": "Temperatura corporal y cortisol en ascenso. Máxima capacidad de atención, memoria de trabajo y coordinación motora."
        },
        {
            "Fase del día": "Mediodía Solar y Recuperación",
            "Ventana Solar": f"Alrededor del mediodía solar ({fmt(sn - timedelta(minutes=30))} - {fmt(sn + timedelta(minutes=60))})",
            "Actividad Recomendada": "Comida principal, pausa activa o siesta breve (<30 min)",
            "Base Fisiológica": "Pico de digestión y ligera caída natural de alerta postprandial. La siesta corta mejora la consolidación de memoria sin alterar el sueño nocturno."
        },
        {
            "Fase del día": "Desaceleración y Transición",
            "Ventana Solar": f"Tarde, 2-3h antes del atardecer ({fmt(ss - timedelta(hours=3))} - {fmt(ss - timedelta(minutes=30))})",
            "Actividad Recomendada": "Reducir intensidad laboral, ejercicio suave, luz ambiental más cálida",
            "Base Fisiológica": "Disminución natural de cortisol y temperatura. Preparación progresiva para la fase de reparación nocturna."
        },
        {
            "Fase del día": "Pre-Sueño y Oscuridad",
            "Ventana Solar": f"1-2h después del atardecer ({fmt(ss + timedelta(minutes=30))} - {fmt(ss + timedelta(hours=90))})",
            "Actividad Recomendada": "Cena ligera, rutina de desconexión digital, lectura, meditación o higiene del sueño",
            "Base Fisiológica": "Ventana óptima para liberación de melatonina. La oscuridad y la ausencia de luz azul facilitan la entrada en sueño profundo y REM."
        }
    ]

    df_routine = pd.DataFrame(routine)
    st.dataframe(df_routine, use_container_width=True, hide_index=True)

    st.warning("⚠️ **Nota importante**: Esta rutina es educativa y no sustituye el criterio médico. Personas con trastornos del sueño, trabajo por turnos o condiciones específicas deben consultar a un profesional de salud.")

# Footer
st.divider()
st.caption("Desarrollado con Streamlit | Datos solares: Open-Meteo API | Última actualización: 2026")
