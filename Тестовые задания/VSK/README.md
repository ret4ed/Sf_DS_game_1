# VSK KASKO — прогноз пролонгации договоров

## Описание задачи
Тестовое задание для страховой компании ВСК. 
Необходимо предсказать `target` (0 — не пролонгирован, 1 — пролонгирован) для строк, где `target = -1` (тестовая выборка).

**Ограничение:** только интерпретируемые модели.

## Данные
- `data/data_vsk.xlsx` — исходные данные (10 863 строки, 30 признаков).
- **Train:** 7 598 строк (target ∈ {0, 1}), **Test:** 3 265 строк (target = -1).
- Дисбаланс классов: 69% / 31%.

## Структура проекта

VSK/
├── configs/config.yaml
├── data/data_vsk.xlsx
├── notebooks/solution.ipynb
├── src/
│ ├── utils.py
│ ├── preprocessing.py 
│ ├── models.py
├── output/predictions.xlsx
├── main.py
├── requirements.txt
└── README.md

## Запуск
```bash
pip install -r requirements.txt
python main.py

Результат: output/predictions.xlsx (ID, predicted_target, probability).