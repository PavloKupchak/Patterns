from dataclasses import dataclass, field
from core.config import INTERVALS_TO_SHOW

@dataclass
class Recommendation:
    strategy_name: str
    verdict: str
    advice: str
    reasons: list = field(default_factory=list)


class RecommendationStrategy:
    key = ""
    title = ""

    def recommend(self, forecast):
        raise NotImplementedError

    def _get_points(self, forecast):
        return forecast.upcoming(INTERVALS_TO_SHOW)


class WalkStrategy(RecommendationStrategy):
    key = "walk"
    title = "Планування прогулянки"
    RAIN_LIMIT = 60
    RAIN_COMFORT = 30
    COLD_LIMIT = -10
    HOT_LIMIT = 32
    COMFORT_MIN, COMFORT_MAX = 10, 25

    def recommend(self, forecast):
        points = self._get_points(forecast)
        if not points:
            return Recommendation(self.title, "Немає даних", "Недостатньо даних для аналізу")

        avg_t = sum(p.temperature_c for p in points) / len(points)
        max_rain = max(p.precipitation_probability for p in points)
        reasons = [f"середня температура {avg_t:.1f}°C", f"макс. ймовірність опадів {max_rain}%"]

        if max_rain >= self.RAIN_LIMIT:
            return Recommendation(self.title, "Не рекомендується", "Високий ризик опадів, краще залишитися вдома", reasons)
        if avg_t < self.COLD_LIMIT or avg_t > self.HOT_LIMIT:
            return Recommendation(self.title, "Не рекомендується", "Екстремальна температура для прогулянки", reasons)
        if self.COMFORT_MIN <= avg_t <= self.COMFORT_MAX and max_rain < self.RAIN_COMFORT:
            return Recommendation(self.title, "Чудово для прогулянки", "Комфортна температура і майже без опадів", reasons)
        return Recommendation(self.title, "Можна, але підготуйтеся", "Погода не ідеальна: візьміть відповідний одяг", reasons)


class ClothesStrategy(RecommendationStrategy):
    key = "clothes"
    title = "Вибір одягу"

    def recommend(self, forecast):
        points = self._get_points(forecast)
        if not points:
            return Recommendation(self.title, "Немає даних", "Недостатньо даних для аналізу")

        min_t = min(p.temperature_c for p in points)
        max_t = max(p.temperature_c for p in points)
        max_rain = max(p.precipitation_probability for p in points)
        reasons = [f"мінімальна температура {min_t:.1f}°C", f"перепад {max_t - min_t:.1f}°C"]

        if min_t < -10:
            verdict, advice = "Зимова екіпіровка", "Пуховик, шапка, шарф, рукавиці, теплі черевики"
        elif min_t < 0:
            verdict, advice = "Тепла куртка", "Зимова куртка, шапка, рукавиці"
        elif min_t < 10:
            verdict, advice = "Демісезонний одяг", "Куртка або пальто, светр"
        elif min_t < 18:
            verdict, advice = "Легка куртка", "Кофта або легка куртка"
        elif min_t < 25:
            verdict, advice = "Легкий одяг", "Футболка і штани, можна взяти тонку кофту"
        else:
            verdict, advice = "Літній одяг", "Легкий одяг, головний убір, вода"

        if max_t - min_t >= 5:
            advice += " Температура сильно змінюється - одягайтеся шарами"
        if max_rain >= 50:
            advice += " Візьміть водостійкий верхній одяг"
            reasons.append(f"опади {max_rain}%")
        return Recommendation(self.title, verdict, advice, reasons)


class RainStrategy(RecommendationStrategy):
    key = "rain"
    title = "Підготовка до опадів"

    def recommend(self, forecast):
        points = self._get_points(forecast)
        if not points:
            return Recommendation(self.title, "Немає даних", "Недостатньо даних для аналізу")

        probs = [p.precipitation_probability for p in points]
        max_rain = max(probs)
        reasons = [f"ймовірності опадів: {probs}"]
        trend = probs[-1] - probs[0]

        if trend >= 20:
            reasons.append("ймовірність опадів зростає")
        elif trend <= -20:
            reasons.append("ймовірність опадів спадає")

        if max_rain < 20:
            verdict, advice = "Парасолька не потрібна", "Опадів майже не очікується"
        elif max_rain < 50:
            verdict, advice = "Візьміть компактну парасольку", "Опади можливі, але малоймовірні"
        elif max_rain < 80:
            verdict, advice = "Парасолька потрібна", "Опади дуже ймовірні"
        else:
            verdict, advice = "Парасолька і непромокальний одяг", "Майже напевно буде дощ"

        if trend >= 20 and max_rain < 50:
            advice += " Але ситуація погіршується, стежте за прогнозом"
        return Recommendation(self.title, verdict, advice, reasons)


STRATEGIES = {
    WalkStrategy.key: WalkStrategy,
    ClothesStrategy.key: ClothesStrategy,
    RainStrategy.key: RainStrategy,
}

def create_strategy(key):
    if key not in STRATEGIES:
        raise ValueError(f"Невідома стратегія: {key}")
    return STRATEGIES[key]()