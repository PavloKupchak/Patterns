# Опис файлів проєкту

## Корінь
| Файл | Призначення |
|---|---|
| `README.md` | Команди: встановлення, навчання, перевірка артефактів, запуск сервісу, тести, додавання нової моделі. |
| `requirements.txt` | Зафіксовані версії бібліотек. |
| `pytest.ini` | Налаштування pytest (шлях до `src`, приховує зайві попередження). |
| `.gitignore` | Виключає кеші, `.venv`, `*.joblib`, CSV з даними. |
| `DESCRIPTION.md` | Цей файл. |

## configs/
| Файл | Призначення |
|---|---|
| `config.yaml` | Усі параметри експерименту: `random_state=42`, джерело даних, пропорції розділення, списки ознак, поріг рідкісних категорій (1 %), `k=15`, параметри моделей (Ridge alpha=10, Forest 200 дерев), які варіанти порівнювати, версія артефактів. |

## src/ (код)
| Файл | Призначення |
|---|---|
| `config.py` | `load_config()` читає YAML; `Settings`/`settings` — налаштування сервісу (версія моделі, каталог артефактів; перевизначаються змінними `MODEL_VERSION`, `ARTIFACTS_DIR`, `CONFIG_PATH`). |
| `interfaces.py` | **Strategy**: спільний абстрактний інтерфейс `PipelineComponent.build()` для моделей і засобів масштабування. |
| `registry.py` | **Factory**: універсальний `Registry` — реєстрація за іменем (`@register`), створення `create(name, **params)`, автоматичне виявлення нових модулів у пакеті (нова реалізація = новий файл). |
| `data/loader.py` | Завантаження даних (OpenML / CSV / synthetic), перейменування `1stFlrSF→FirstFlrSF`, видалення `Id`, вибір 12 ознак і приведення типів. |
| `data/split.py` | Розділення 70/15/15 двома викликами `train_test_split`; клас `DataSplit`, збереження індексів. |
| `preprocessing/engineer.py` | Нові ознаки `TotalSF`, `HouseAge` (`add_features`) і sklearn-обгортка `FeatureEngineer` — входить у збережений конвеєр. |
| `preprocessing/preprocess.py` | `RareCategoryGrouper` (рідкісні райони → `Other`, навчається на train) і `build_preprocessor`: нуль для `TotalBsmtSF`/`GarageCars`, медіана, найчастіше значення, `OneHotEncoder(handle_unknown="ignore")`. |
| `features/selector.py` | Відбір ознак `SelectKBest(f_regression, k=15)` або `passthrough`. |
| `scaling/scalers.py` | **Strategy + Factory**: `standard`, `minmax`, `none` та `scaler_factory`. |
| `models/base.py` | Базовий клас `BaseModel` (Strategy). |
| `models/factory.py` | **Factory**: `model_factory` і декоратор `register_model`. |
| `models/dummy.py` | `DummyRegressor(strategy="median")` — базова модель. |
| `models/ridge.py` | `Ridge(alpha=10.0)`. |
| `models/forest.py` | `RandomForestRegressor(n_estimators=200, random_state=42)`. |
| `pipeline/trainer.py` | Збирає повний конвеєр (`build_pipeline`), порівнює варіанти на валідації, оцінює вплив нових ознак, обирає найкращий, один раз рахує test, будує графіки, зберігає артефакти й `docs/results.*`. Запуск: `python -m src.pipeline.trainer`. |
| `pipeline/verify.py` | Перевірка в новому процесі: прогнози 5 об'єктів валідації після завантаження збігаються з тими, що були під час навчання. |
| `evaluation/metrics.py` | MAE, RMSE, R² (у доларах). |
| `evaluation/plots.py` | Графіки «прогноз — факт» і гістограма залишків. |
| `repository/base.py` | **Repository**: абстрактний `ModelRepository` і виняток `ModelNotFoundError`. |
| `repository/local.py` | `LocalModelRepository` — єдине місце з joblib і шляхами; `save()`/`load()` для `model.joblib`, `feature_schema.json`, `metadata.json`. |
| `services/prediction_service.py` | **Facade**: `PredictionService` з `predict_one`, `predict_many`, `info`, `features`; артефакти вантажаться один раз; захист від NaN і від'ємних цін. |
| `api/schemas.py` | pydantic-схеми: `HouseFeatures` (12 полів з обмеженнями), відповіді, пакетний запит (до 100). |
| `api/deps.py` | `Depends`-залежності: кешований сервіс, `503` якщо моделі немає. |
| `api/app.py` | Кінцеві точки `/health`, `/model/info`, `/features`, `/predict`, `/predict/batch` без викликів pandas/sklearn. |

## tests/
| Файл | Призначення |
|---|---|
| `conftest.py` | Фікстури: навчання міні-конвеєра на штучних даних, підміна сервісу через `dependency_overrides`. |
| `test_api.py` | 200 і додатний прогноз; 422 без поля; 422 при від'ємній площі; однакові запити → однаковий прогноз; невідомий район без помилки; 503 без моделі; health, features, batch. |
| `test_components.py` | Фабрики, нові ознаки, `RareCategoryGrouper` (навчання лише на train). |

## notebooks/, docs/, scripts/
| Файл | Призначення |
|---|---|
| `notebooks/01_eda.ipynb` | EDA лише на train за табл. 3 завдання + таблиця висновків для заповнення. |
| `docs/report.md` | Шаблон звіту за пунктами (а)–(к). |
| `docs/uml.png` | Діаграма класів. |
| `scripts/make_uml.py` | Перегенерація `docs/uml.png`. |
| `artifacts/v1/` | Сюди після навчання потрапляють `model.joblib`, `feature_schema.json`, `metadata.json`. |
