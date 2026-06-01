# modelos_ia.py
import numpy as np
from sklearn.ensemble import IsolationForest
import tensorflow as tf
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense

class MotorAIOps:
    def __init__(self):
        # 1. Inicializar Isolation Forest (Aprendizaje No Supervisado)
        # Contaminación estimada de anomalías: 5%
        self.detector_anomalias = IsolationForest(contamination=0.05, random_state=42)
        self.entrenado = False
        
        # 2. Inicializar Red Neuronal LSTM básica para series de tiempo
        self.modelo_lstm = Sequential([
            LSTM(16, activation='relu', input_shape=(5, 1)), # Evalúa últimas 5 secuencias
            Dense(1) # Predice el siguiente valor de tráfico
        ])
        self.modelo_lstm.compile(optimizer='adam', loss='mse')
        
        # Historial en memoria para alimentar la ventana temporal de la LSTM
        self.historial_trafico = []

    def calibrar_entorno_inicial(self, datos_normales_derivados):
        """
        Entrena el Isolation Forest con los primeros datos estables 
        (En un entorno real, aquí usarías el dataset CICIDS2017).
        """
        # datos_normales_derivados debe ser una matriz/lista de características numéricas
        X = np.array(datos_normales_derivados)
        self.detector_anomalias.fit(X)
        self.entrenado = True
        print("-> Motor de IA: Isolation Forest calibrado con éxito.")

    def evaluar_anomalia_instantanea(self, vector_derivado):
        """
        Retorna 1 si es tráfico normal, -1 si detecta degradación del cableado.
        """
        if not self.entrenado:
            return 1 # Si no está entrenado, asume normalidad provisional
        
        X = np.array([vector_derivado])
        prediccion = self.detector_anomalias.predict(X)[0]
        # score_anomalia se acerca a menor a 0 si es muy atípico
        score = self.detector_anomalias.decision_function(X)[0]
        return prediccion, score

    def predecir_siguiente_trafico(self, tasa_octetos_actual):
        """
        Usa la LSTM para pronosticar el comportamiento de ocupación del canal.
        """
        self.historial_trafico.append(tasa_octetos_actual)
        if len(self.historial_trafico) > 5:
            self.historial_trafico.pop(0) # Mantener solo los últimos 5 minutos
            
        if len(self.historial_trafico) < 5:
            return tasa_octetos_actual * 1.05 # Predicción dummy mientras se llena el búfer
        
        # Dar formato a la ventana temporal para Keras (samples, timesteps, features)
        entrada_lstm = np.array(self.historial_trafico).reshape(1, 5, 1)
        prediccion = self.modelo_lstm.predict(entrada_lstm, verbose=0)[0][0]
        return float(prediccion)
