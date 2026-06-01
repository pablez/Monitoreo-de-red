# conector_influx.py
from datetime import datetime
from influxdb_client import InfluxDBClient, Point
from influxdb_client.client.write_api import SYNCHRONOUS

# Configuración idéntica a la de tu docker-compose.yml
URL = "http://localhost:8086"
# NOTA: Debes cambiar este TOKEN por el que te genere la interfaz de InfluxDB (http://localhost:8086)
TOKEN = "eAPaIWOyH3BPZXrjQXQXNvnticeWHc-wLOGuyta3eJeZIOy_UvyKHxvDtZsEi6g83l8MYS7y8mVigDanwSwdnQ==" 
ORG = "aiops_org"
BUCKET = "red_telemetria"

class InfluxConector:
    def __init__(self):
        # Inicializa el cliente oficial de InfluxDB
        self.cliente = InfluxDBClient(url=URL, token=TOKEN, org=ORG)
        self.write_api = self.cliente.write_api(write_options=SYNCHRONOUS)

    def enviar_metricas_red(self, interfaz, metricas_logicas, ai_resultados):
        """
        Envia las métricas crudas y las predicciones de la IA a InfluxDB.
        """
        point = Point("estado_enlace") \
            .tag("interfaz", interfaz) \
            .time(datetime.utcnow())
        
        # 1. Añadir variables lógicas de Capa 2 (IF-MIB y EtherLike-MIB)
        for nombre, valor in metricas_logicas.items():
            point.field(nombre, float(valor))
            
        # 2. Añadir veredictos y scores del motor de IA
        for nombre_ia, valor_ia in ai_resultados.items():
            point.field(nombre_ia, float(valor_ia))

        # Escribir en la base de datos
        self.write_api.write(bucket=BUCKET, org=ORG, record=point)
        print(f"[{datetime.now().strftime('%H:%M:%S')}] Datos enviados exitosamente a InfluxDB.")

    def cerrar(self):
        self.cliente.close()
