"""Модуль препроцессинга данных для задачи"""
from __future__ import annotations

import pandas as pd
import numpy as np
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, OrdinalEncoder, StandardScaler

class DataPreprocessor:
    """Класс для очистки и преобразования данных.
    Разделен на два этапа: fit (обучение на train) и transform (применение к train/test)
    """
    def __init__(self):
        #Здесь хранятся названия колонок
        self.high_card_cols = ["Model", "passport_region", "Brand", "Filial"]
        self.binary_cols = ["Type_ts", "VIP", "GAP", "married", "channel - map", "kvs_type"]
        self.low_card_cols = ["product", "category", "deduct", "deduct_amount", "Bank", "sex"]
        self.numeric_cols = ["Yr_production", "KBM", "KBM_prol_est", "delta_kbm", "Age", "Exp", 
                             "Amount - gr", "premium_car", "price_gr", "discount", "price_prc",
                             'OSAGO_clnt']
        
        self.preprocessor = None
        
    def clean_text_columns(self, df: pd.DataFrame) -> pd.DataFrame:
        """1. Убираем пробелы и превращаем пустые строки в NaN"""
        df = df.copy()
        text_cols = df.select_dtypes(include=['str', 'object']).columns
        for col in text_cols:
            #Убираем пробелы по краям
            df[col] = df[col].apply(lambda x: x.strip() if isinstance(x, str) else x)
            #Пустые строки -> NaN
            df[col] = df[col].replace('', np.nan)
        return df
    
    def handle_missing(self, df: pd.DataFrame) -> pd.DataFrame:
        """2. Заполнение пропусков (VIP и sex)."""
        df = df.copy()
        #VIP: 97% пропусков -> интерпретируем как "Нет"
        df["VIP"] = df["VIP"].fillna('Нет')
        #sex: 5 пропусков -> "н.д."
        df["sex"] = df["sex"].fillna('н.д.')
        
        #Приводим все категориальные колонки к строковому типу
        cat_cols = self.high_card_cols + self.binary_cols + self.low_card_cols
        for col in cat_cols:
            df[col] = df[col].astype(str).replace('nan', np.nan)
            
        return df
    
    def build_pipeline(self) -> ColumnTransformer:
        """Создаем пайплайн трансформаций для разных типов данных"""
        
        #1. Числовые колонки: заполняем пропуски медианой + масштабируем
        numeric_transformer = Pipeline(steps=[
            ('imputer', SimpleImputer(strategy='median')),
            ('scaler', StandardScaler())
        ])
        
        #2. Высокая кардинальность: OrdinalEncoder
        high_card_transformer = Pipeline(steps=[
            ('imputer', SimpleImputer(strategy='constant', fill_value='н.д.')),
            ('ordinal', OrdinalEncoder(handle_unknown='use_encoded_value', unknown_value=-1))
        ])
        
        #3. Низкая кардиальность и бинарные: OneHotEncoder
        low_card_transformer = Pipeline(steps=[
            ('imputer', SimpleImputer(strategy='constant', fill_value='н.д.')),
            ('onehot', OneHotEncoder(handle_unknown='ignore', sparse_output=False))
        ])
        
        #Собираем все вместе через ColumnTransformer
        preprocessor = ColumnTransformer(
            transformers=[
                ('num', numeric_transformer, self.numeric_cols),
                ('high_card', high_card_transformer, self.high_card_cols),
                ('low_card', low_card_transformer, self.low_card_cols + self.binary_cols)
            ],
            remainder='drop' #ID и target выкидываем
        )
        return preprocessor
    
    def fit(self, df: pd.DataFrame) -> "DataPreprocessor":
        """Обучает препроцессор на тренировочных данных (запоминает медианы, категории)."""
        #1. Чистим текст и заполняем пропуски
        df = self.clean_text_columns(df)
        df = self.handle_missing(df)
        
        #2. Создаем пайплайн и обучаем его 
        self.preprocessor = self.build_pipeline()
        self.preprocessor.fit(df)
        return self
    
    def transform(self, df: pd.DataFrame) -> np.ndarray:
        """Применяет обученный препроцессор к данным (train или test)."""
        #1. Чистим текст и заполняем пропуски
        df = self.clean_text_columns(df)
        df = self.handle_missing(df)
        
        #2. Применяем трансформацию
        if self.preprocessor is None:
            raise RuntimeError("Препроцессор не обучен. Сначала вызовите fit()")
        return self.preprocessor.transform(df)
    
    def fit_transform(self, df: pd.DataFrame) -> np.ndarray:
        """Обучает и сразу трансформирует (для train)."""
        return self.fit(df).transform(df)
    