"""Demodulación PAM y FSK por distancia mínima."""

from common.constellations import build_constellation
from common.data_types import DemodulatedData, ModulatedData
from config import ModulationConfig
import numpy as np


def demodulation(
    modulated: ModulatedData, config: ModulationConfig,
) -> DemodulatedData:
    """Selecciona el demodulador PAM o FSK y recupera la secuencia binaria.

    Args:
        modulated: Coordenadas recibidas (N, D).
        config: Parámetros compartidos con el transmisor.

    Returns:
        Coordenadas decididas y etiquetas binarias concatenadas.

    Raises:
        ValueError: Si el esquema indicado es distinto de PAM y FSK.
    """
    if config.tipo == "PAM":
        return demodulation_PAM(modulated, config)
    elif config.tipo == "FSK":
        return demodulation_FSK(modulated, config)
    else:
        raise ValueError(
            f"La modulación debe ser 'PAM' o 'FSK', no '{config.tipo}'."
        )


def demodulation_PAM(
    modulated: ModulatedData, config: ModulationConfig,
) -> DemodulatedData:
    """Decide símbolos PAM y recupera sus etiquetas binarias.

    Args:
        modulated: Coordenadas recibidas (N, 1).
        config: Configuración PAM usada en el transmisor.

    Returns:
        N símbolos de la constelación y sus etiquetas binarias concatenadas.

    Notes:
        En empates de distancia se elige la primera fila de la constelación.
    """
    constellation = build_constellation(config)
    simbolos_ruidosos = modulated.symbols
    simbolo_decidido = []
    bits = ""
    for symbol in simbolos_ruidosos:
        distances = [abs(symbol - s) for s in constellation.symbols]# Calcular la distancia a cada símbolo de la constelación
        
        closest_index = distances.index(min(distances))# Encontrar el índice del símbolo más cercano

        simbolo_decidido.append(constellation.symbols[closest_index])
        
        bits += constellation.labels[closest_index]

    simbolo_decidido = np.array(simbolo_decidido)  # Convertir la lista de símbolos decididos a un array de NumPy
    
    return DemodulatedData(symbols=simbolo_decidido, bits=bits)    


def demodulation_FSK(
    modulated: ModulatedData, config: ModulationConfig,
) -> DemodulatedData:
    """Decide símbolos de FSK ortogonal con recepción coherente.

    Args:
        modulated: Coordenadas recibidas (N, M).
        config: Configuración FSK usada en el transmisor.

    Returns:
        N símbolos de la constelación y sus etiquetas binarias concatenadas.

    Notes:
        En empates de distancia se elige la primera fila de la constelación.
    """
    constellation = build_constellation(config)
    symbolos_ruidosos = modulated.symbols
    simbolo_decidido = []
    bits = ""
    for symbol in symbolos_ruidosos:
        distances = [np.linalg.norm(symbol - s) for s in constellation.symbols]# Calcular la distancia a cada símbolo de la constelación
        
        closest_index = distances.index(min(distances))# Encontrar el índice del símbolo más cercano

        simbolo_decidido.append(constellation.symbols[closest_index])
        
        bits += constellation.labels[closest_index]

    simbolo_decidido = np.array(simbolo_decidido)  # Convertir la lista de símbolos decididos a un array de NumPy

    return DemodulatedData(symbols=simbolo_decidido, bits=bits)
