# simulador.py
import os
import random

class SimuladorSNMP:
    def __init__(self):
        # Nombre de tu interfaz de red real en Ubuntu (obtenida de tu comando)
        self.interfaz = "wlo1" 
        self.ruta_estadisticas = f"/sys/class/net/{self.interfaz}/statistics/"

    def _leer_contador_sistema(self, nombre_archivo, valor_defecto):
        """Lee los contadores reales de la tarjeta de red desde el kernel de Linux."""
        try:
            ruta_completa = os.path.join(self.ruta_estadisticas, nombre_archivo)
            with open(ruta_completa, "r") as f:
                return int(f.read().strip())
        except Exception:
            # Si hay un error (ej. interfaz apagada), devuelve un valor por defecto
            return valor_defecto

    def obtener_datos_puerto(self, forzar_anomalia=False):
        """
        Extrae los bytes y errores REALES consumidos por tu Wi-Fi 'BARBERSHOP'.
        """
        # 1. Leer bytes reales recibidos (Equivalente a ifInOctets en SNMP)
        ifInOctets = self._leer_contador_sistema("rx_bytes", 1000000)
        
        # 2. Leer errores reales de recepción (Equivalente a errores de red)
        dot3StatsFCSErrors = self._leer_contador_sistema("rx_errors", 0)
        
        # 3. Leer paquetes descartados (Equivalente a descartes por saturación)
        ifInDiscards = self._leer_contador_sistema("rx_dropped", 0)
        
        # 4. Latencia aproximada (Simulada para mantener estabilidad)
        latencia = round(random.uniform(5.0, 25.0), 2)

        return {
            "ifInOctets": ifInOctets,
            "dot3StatsFCSErrors": dot3StatsFCSErrors,
            "dot3StatsSymbolErrors": 0, # Exclusivo de cable de cobre, se deja en 0 para Wi-Fi
            "ifInDiscards": ifInDiscards,
            "latencia": latencia
        }
