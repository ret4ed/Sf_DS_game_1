"""End-to-end пайплайн: загрузка -> препроцессинг -> обучение -> прогноз -> Excel."""
import sys
import os
import yaml
import pandas as pd

#Добавляем src в пути
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.utils import load_raw_data
from src.preprocessing import DataPreprocessor
from src.models import LogisticModel

def main(config_path: str = "configs/config.yaml"):
    #1. Читаем конфиг
    with open(config_path, "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)
        
    #2. Загружаем данные
    print("Загрузка данных")
    df = load_raw_data(config["paths"]["raw_data"], config['paths']["sheet_data"])
    
    #3. Разделяем на train/test
    target_col = config["target"]["column"]
    train_df = df[df[target_col].isin(config["target"]["train_values"])].copy()
    test_df = df[df[target_col] == config["target"]["test_value"]].copy()
    
    print(f"Train: {train_df.shape}, Test: {test_df.shape}")
    
    #4. Препроцессинг
    print("Препроцессинг")
    preprocessor = DataPreprocessor()
    y_train = train_df[target_col].values
    X_train = preprocessor.fit_transform(train_df)
    X_test = preprocessor.transform(test_df)
    
    #5. Обучение модели
    print("Обучение модели")
    model_params = config["models"]['logistic']
    model = LogisticModel(**model_params)
    model.fit(X_train, y_train)
    
    #6. Прогноз
    print("Прогноз")
    y_proba = model.predict_proba(X_test)
    y_pred = model.predict(X_test)
    
    #7. Сохранение
    results = pd.DataFrame({
        config["target"]["id_column"]: test_df[config["target"]["id_column"]].values,
        "predicted_target": y_pred,
        "probability": y_proba
    })
    results.to_excel(config["paths"]["output"], index=False)
    print(f"Результат сохранен в {config['paths']['output']}")
    
if __name__ == "__main__":
    main()