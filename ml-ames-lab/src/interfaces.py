"""Спільний інтерфейс для взаємозамінних компонентів конвеєра.

Pattern: Strategy — і засоби масштабування, і моделі реалізують PipelineComponent,
тому код навчання працює з будь-яким із них однаково (через build()).
"""
from abc import ABC, abstractmethod


class PipelineComponent(ABC):
    name: str = "component"

    @abstractmethod
    def build(self):
        """Повертає об'єкт, сумісний з scikit-learn (або рядок 'passthrough')."""
