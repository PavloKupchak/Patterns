# ml-ames-lab — регресія цін на житло (Ames Housing) + FastAPI

Повний цикл: розділення даних → EDA → обробка → нові ознаки → відбір ознак → масштабування →
3 моделі → збереження артефактів → вебсервіс → тести. Патерни: **Strategy, Factory, Facade, Repository**.

## 1. Встановлення
```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## 2. Дані
За замовчуванням дані тягнуться з OpenML (`data.source: openml` у `configs/config.yaml`).
Якщо інтернету/OpenML немає — покладіть `train.csv` (Kaggle «House Prices») у `data/train.csv`
і поставте `data.source: csv`. Значення `synthetic` — штучні дані лише для перевірки коду.

## 3. Навчання
```bash
python -m src.pipeline.trainer
```
Скрипт порівнює варіанти на валідації, обирає найкращий, один раз рахує test,
зберігає `artifacts/v1/*`, графіки в `docs/figures/` і таблиці в `docs/results.md`.

Перевірка збережених артефактів (окремий процес):
```bash
python -m src.pipeline.verify
```

## 4. Запуск сервісу
```bash
uvicorn src.api.app:app --reload
```
Документація: http://127.0.0.1:8000/docs . Без навчених артефактів `/predict` повертає 503.

## 5. Тести
```bash
pytest
```
Тести не потребують інтернету й реальних артефактів: навчають маленький конвеєр на штучних даних.

## 6. Як додати нову модель або засіб масштабування (без змін наявного коду)
1. Створіть файл, наприклад `src/scaling/robust.py`:
   ```python
   from sklearn.preprocessing import RobustScaler
   from src.scaling.scalers import ScalerStrategy, register_scaler

   @register_scaler("robust")
   class RobustScalerStrategy(ScalerStrategy):
       def build(self):
           return RobustScaler()
   ```
2. Додайте ім'я в `configs/config.yaml` → `experiments.scalers.ridge: [standard, robust]`.

Для моделі — те саме в `src/models/` з `@register_model("ім'я")` і параметрами в секції `models:`.

## 7. Структура
Див. `DESCRIPTION.md` — опис кожного файлу.
