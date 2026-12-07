"""Pattern: Factory — створення моделі за іменем із configs/config.yaml.

    model = model_factory.create("ridge", alpha=10.0).build()

Нова модель: створіть файл у src/models/ із класом, позначеним @register_model("ім'я"),
і додайте її параметри в config.yaml (секція models).
"""
from src.registry import Registry

model_factory = Registry("модель", "src.models")
register_model = model_factory.register
