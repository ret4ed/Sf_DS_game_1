"""Служебные функции: загрузка данных и проверки качества датасета."""

from __future__ import annotations
from pathlib import Path
import pandas as pd

def load_raw_data(path: str | Path, sheet_name: str = 'data_full') ->pd.DataFrame:
    """Читаем лист с данными из Excel и убираем пробелы в названиях колонок."""
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Файл не найден: {path}")
    df = pd.read_excel(path, sheet_name=sheet_name)
    df.columns = [c.strip() for c in df.columns]
    return df

def describe_dataset(df: pd.DataFrame, target_col: str = "target", 
                     id_col: str = "ID") -> dict:
    """Считаем базовые проверки датасета и возвращаем словарь с числами."""
    report: dict = {}
    report["total_rows"] = len(df)
    report["n_features"] = df.shape[1]
    
    if target_col not in df.columns:
        raise KeyError(f"Колонка target '{target_col}' не найдена")
    
    target_counts = df[target_col].value_counts(dropna=False).to_dict()
    report["target_counts"] = target_counts
    
    expected = {-1, 0, 1}
    unexpected = set(target_counts.keys()) - expected
    report["unexpected_targets"] = unexpected 
    
    if id_col in df.columns:
        report["duplicate_ids"] = int(df[id_col].duplicated().sum())
    else:
        report["duplicate_ids"] = None
        
    report["n_train"] = int(df[target_col].isin([0,1]).sum())
    report["n_test"] = int((df[target_col] == -1).sum())
    return report

def print_dataset_report(report:dict) -> None:
    """Печатаем отчет по датасету."""
    print("=" * 60)
    print("ОТЧЁТ ПО ДАТАСЕТУ")
    print("=" * 60)
    print(f"Всего строк:        {report['total_rows']}")
    print(f"Признаков:          {report['n_features']}")
    print(f"Строк для обучения: {report['n_train']}  (target ∈ {{0, 1}})")
    print(f"Строк для прогноза: {report['n_test']}   (target = -1)")
    print(f"Дубли по ID:        {report['duplicate_ids']}")
    print(f"Распределение target: {report['target_counts']}")
    if report["unexpected_targets"]:
        print(f"⚠ Неожиданные значения target: {report['unexpected_targets']}")
    else:
        print("Неожиданных значений target нет — ок")
    print("=" * 60)