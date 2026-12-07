"""Крок 6: засоби масштабування.

Pattern: Strategy — standard / minmax / none мають однаковий інтерфейс build().
Pattern: Factory — scaler_factory.create("standard") створює засіб за іменем із конфігурації.
Новий засіб: створіть новий файл у src/scaling/ із класом, позначеним @register_scaler("ім'я").
"""
from sklearn.preprocessing import MinMaxScaler, StandardScaler

from src.interfaces import PipelineComponent
from src.registry import Registry

scaler_factory = Registry("засіб масштабування", "src.scaling")
register_scaler = scaler_factory.register


class ScalerStrategy(PipelineComponent):
    """Спільний інтерфейс усіх засобів масштабування."""


@register_scaler("standard")
class StandardScalerStrategy(ScalerStrategy):
    def build(self):
        return StandardScaler()          # z = (x - mean) / std, за train


@register_scaler("minmax")
class MinMaxScalerStrategy(ScalerStrategy):
    def build(self):
        return MinMaxScaler()            # приведення до [0, 1], за train


@register_scaler("none")
class NoScalerStrategy(ScalerStrategy):
    def build(self):
        return "passthrough"             # без масштабування
