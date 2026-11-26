"""Configuración de fuente, modulación y canal."""

from dataclasses import dataclass
from math import isfinite
from numbers import Integral, Real
from pathlib import Path

import numpy as np

from common.data_types import ChannelCodeConfig, ChannelConfig

GROUP_4_CHANNEL_CODE = ChannelCodeConfig(
    n=10,
    k=4,
    generator_matrix=np.array(
        [
            [1, 1, 0, 1, 0, 0, 1, 0, 0, 0],
            [1, 0, 1, 0, 1, 0, 0, 1, 0, 0],
            [0, 1, 1, 1, 0, 1, 0, 0, 1, 0],
            [1, 1, 0, 1, 1, 1, 0, 0, 0, 1],
        ],
        dtype=np.uint8,
    ),
)

@dataclass
class SimulationConfig:
    """Rutas del sistema de comunicaciones.

    Attributes:
        input_file: Ruta del archivo de entrada .txt UTF-8.
        output_file: Ruta del futuro archivo recibido .txt UTF-8.
    """

    input_file: Path
    output_file: Path


def load_config() -> SimulationConfig:
    """Devuelve una configuración de ejemplo.

    Returns:
        Rutas absolutas a res/muchos_martin_fierro.txt y res/output.txt.

    Notes:
        No lee ni crea archivos. Las rutas pueden editarse aquí.
    """
    root = Path(__file__).resolve().parent
    return SimulationConfig(root / "res/muchos_martin_fierro.txt", root / "res/output.txt")


@dataclass
class ModulationConfig:
    """Configuración de la modulación.

    Attributes:
        M: Cantidad de símbolos en la constelación.
        tipo: Esquema asignado al grupo: 'PAM' o 'FSK'.
        Eb: Energía media de bit de información; por defecto unitaria.
        labeling: Etiquetado Gray reflejado o binario natural.
        code_rate: Tasa de codificación de canal k/n; 1.0 sin codificación.
    """

    M: int
    tipo: str
    Eb: float = 1.0
    labeling: str = "gray"
    code_rate: float = 1.0


def load_modulation_config(M: int, tipo: str, Eb: float = 1.0) -> ModulationConfig:
    """Construye y valida una configuración con las etiquetas y tasa por defecto.

    Args:
        M: Cantidad de símbolos en la constelación.
        tipo: 'PAM' o 'FSK'.
        Eb: Energía de bit solicitada.

    Returns:
        Una instancia de ModulationConfig con los parámetros especificados.

    Raises:
        TypeError: Si los parámetros tienen tipos incompatibles.
        ValueError: Si los parámetros quedan fuera del dominio admitido.

    Notes:
        labeling y code_rate toman los valores por defecto de la dataclass;
        pueden especificarse al construir ModulationConfig directamente.
    """
    config = ModulationConfig(M, tipo, Eb)
    validate_modulation_config(config)
    return config

def validate_modulation_config(config: ModulationConfig) -> None:
    """Valida los parámetros admitidos, sin modificar la configuración.

    Args:
        config: Esquema PAM/FSK, M, energía, etiquetamiento y tasa de código.

    Returns:
        None cuando la configuración sea válida.

    Raises:
        ValueError: Para M fuera de 2, 4, 8, 16,
            esquema o etiquetas desconocidos, Eb no finita o no positiva,
            y code_rate no finita o fuera de (0, 1].
        TypeError: Para tipos incompatibles; M debe ser entero y Eb y
            code_rate deben ser reales. No se admiten booleanos como números.

    Notes:
        Admite 'gray' y 'binary' en ambos esquemas. Verifica el dominio del
        contrato, no que todos los algoritmos solicitados estén implementados.
    """
    if not isinstance(config, ModulationConfig):
        raise TypeError("config debe ser una instancia de ModulationConfig.")
    if isinstance(config.M, bool) or not isinstance(config.M, Integral):
        raise TypeError("M debe ser un entero y no un booleano.")
    if config.M not in (2, 4, 8, 16):
        raise ValueError("M debe ser 2, 4, 8 o 16.")
    if not isinstance(config.tipo, str):
        raise TypeError("tipo debe ser una cadena.")
    if config.tipo not in ("PAM", "FSK"):
        raise ValueError("tipo debe ser 'PAM' o 'FSK'.")
    if not isinstance(config.labeling, str):
        raise TypeError("labeling debe ser una cadena.")
    if config.labeling not in ("gray", "binary"):
        raise ValueError("labeling debe ser 'gray' o 'binary'.")
    for name, value in (("Eb", config.Eb), ("code_rate", config.code_rate)):
        if isinstance(value, bool) or not isinstance(value, Real):
            raise TypeError(f"{name} debe ser un número real y no un booleano.")
        try:
            finite = isfinite(value)
        except OverflowError:
            finite = False
        if not finite or value <= 0:
            raise ValueError(f"{name} debe ser finito y mayor que cero.")
    if config.code_rate > 1:
        raise ValueError("code_rate debe pertenecer al intervalo (0, 1].")

def load_channel_config(ebno_dB: float, eb: float) -> ChannelConfig:
    """Calcula N0 a partir de Eb nominal y Eb/N0 de información en dB."""
    ebno_veces = 10 ** (ebno_dB / 10)  # Convertir dB a lineal
    N0 = eb / ebno_veces  # Densidad espectral de potencia del ruido
    return ChannelConfig(ebno_dB=ebno_dB, N0=N0)
