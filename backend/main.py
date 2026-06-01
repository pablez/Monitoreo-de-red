# main.py
import time
from simulador import SimuladorSNMP
from modelos_ia import MotorAIOps  # Nota: si marca error de importación usa: from modelos_ia import MotorAIOps
from conector_influx import InfluxConector

def calcular_derivada(actual, anterior):
    """Calcula la tasa de cambio real por intervalo de tiempo."""
    return {k: max(0, actual[k] - anterior[k]) if k != "latencia" else actual[k] for k in actual}

def ejecutar_pipeline():
    print("=== INICIANDO PROTOTIPO DE DIAGNÓSTICO AIOps ===")
    
    # Instanciar componentes
    simulador = SimuladorSNMP()
    ia = MotorAIOps()
    db = InfluxConector()
    
    # 1. Fase de Calibración Rápida de la IA (Simulamos recolección de datos base)
    print("Calibrando algoritmos con tráfico base...")
    datos_base = []
    anterior = simulador.obtener_datos_puerto()
    
    for _ in range(20): # Recolectamos 20 muestras normales para entrenamiento rápido
        time.sleep(0.1)
        actual = simulador.obtener_datos_puerto()
        derivada = calcular_derivada(actual, anterior)
        # Convertir a vector de características para la IA
        vector = [derivada["ifInOctets"], derivada["dot3StatsFCSErrors"], derivada["latencia"]]
        datos_base.append(vector)
        anterior = actual
        
    ia.calibrar_entorno_inicial(datos_base)
    
    # 2. Bucle en tiempo real
    print("\nSistema ejecutándose en tiempo real. Presiona CTRL+C para detener.")
    contador_ciclos = 0
    
    try:
        while True:
            # Cada 3 iteraciones provocamos una anomalía física (simulando daño o ruido)
            contador_ciclos += 1
            forzar_falla = True if contador_ciclos % 7 == 0 else False
            
            # Polling del Switch (Simulado)
            datos_brutos = simulador.obtener_datos_puerto(forzar_anomalia=forzar_falla)
            
            # Ingeniería de Características (Derivada temporal de Capa 2)
            metricas_calculadas = calcular_derivada(datos_brutos, anterior)
            anterior = datos_brutos
            
            # Pasar datos por el Motor de IA
            vector_actual = [metricas_calculadas["ifInOctets"], metricas_calculadas["dot3StatsFCSErrors"], metricas_calculadas["latencia"]]
            
            resultado_status, resultado_score = ia.evaluar_anomalia_instantanea(vector_actual)
            trafico_futuro_lstm = ia.predecir_siguiente_trafico(metricas_calculadas["ifInOctets"])
            
            # Consolidar resultados analíticos
            resultados_ia = {
                "ia_isolation_forest_status": resultado_status, # 1 = Normal, -1 = Degradación física
                "ia_anomaly_score": resultado_score,
                "ia_lstm_trafico_predicho": trafico_futuro_lstm
            }
            
            # Enviar todo a InfluxDB
            db.enviar_metricas_red(interfaz="GigabitEthernet0/1", metricas_logicas=metricas_calculadas, ai_resultados=resultados_ia)
            
            # Intervalo de Monitoreo (puedes cambiarlo a 2 o 5 segundos para pruebas rápidas)
            time.sleep(3)
            
    except KeyboardInterrupt:
        print("\nDeteniendo prototipo...")
    finally:
        db.cerrar()
        print("Conexiones cerradas limpiamente. Prototipo finalizado.")

if __name__ == "__main__":
    ejecutar_pipeline()
