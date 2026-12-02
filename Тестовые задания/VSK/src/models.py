"""Модели для прогноза пролонгации"""
from __future__ import annotations

from abc import ABC, abstractmethod

import pandas as pd
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier

class BaseModel(ABC):
    """Абсрактный интерфейс интерпретируемой модели."""
    name: str = "base"
    
    def __init__(self, random_state: int = 42):
        self.random_state = random_state
        self.model = None
        self.feature_names_: list[str] | None = None
        
    @abstractmethod
    def fit(self, X: pd.DataFrame, y: pd.Series) -> "BaseModel":
        ...
        
    def predict(self, X: pd.DataFrame) -> np.ndarray:
        self._check_fitted()
        return self.model.predict(X)
    
    def predict_proba(self, X: pd.DataFrame) -> np.ndarray:
        self._check_fitted()
        return self.model.predict_proba(X)[:, 1]
    
    def get_feature_importance(self) -> pd.DataFrame:
        self._check_fitted()
        raise NotImplementedError(f"{self.name}: важность признаков не реализована")
    
    def _check_fitted(self):
        if self.model is None:
            raise RuntimeError(f"{self.name}: модель не обучена (вызови fit)")
        
class LogisticModel(BaseModel):
    """Логистическая регрессия. Интерпретация - коэффициенты / odds ratio."""
    name = "logistic"
    
    def __init__(self, C: float = 1.0, penalty: str = "l2",
                 class_weight=None, random_state: int = 42):
        super().__init__(random_state)
        self.C = C
        self.penalty = penalty
        self.class_weight = class_weight
        
    def fit(self, X, y):
        self.model = LogisticRegression(
            C=self.C, solver='lbfgs',
            class_weight=self.class_weight, max_iter=2000,
            random_state=self.random_state,
        )
        self.model.fit(X, y)
        self.feature_names_ = list(X.columns) if hasattr(X, 'columns') else None
        return self
    
    def get_feature_importance(self) -> pd.DataFrame:
        self._check_fitted()
        coefs = self.model.coef_[0]
        #Если названия колонок нет, создаем индексы
        names = self.feature_names_ if self.feature_names_ else[f"f{i}" for i in 
                                                                range(len(coefs))]
        return pd.DataFrame({
            "feature": names,
            "coef": coefs,
            "odds_ratio": np.exp(coefs), 
        }).sort_values("coef", key=np.abs, ascending=False)
        
class TreeModel(BaseModel):
    """Решающее дерево ограниченной глубины. Интерпретация - правила."""
    name = 'tree'
        
    def __init__(self, max_depth: int = 4, min_samples_leaf: int = 10,
                 class_weight=None, random_state: int = 42):
        super().__init__(random_state)
        self.max_depth = max_depth
        self.min_samples_leaf = min_samples_leaf
        self.class_weight = class_weight
            
    def fit(self, X, y):
        self.model = DecisionTreeClassifier(
            max_depth=self.max_depth,
            min_samples_leaf=self.min_samples_leaf,
            class_weight=self.class_weight,
            random_state=self.random_state,     
        )
        self.model.fit(X, y)
        self.feature_names_ = list(X.columns) if hasattr(X, 'columns') else None
        return self
        
    def get_feature_importance(self) -> pd.DataFrame:
        self._check_fitted()
        names = self.feature_names_ if self.feature_names_ else[f"f{i}" for i in 
                                                                range(len(self.model.feature_importances_))]
        return pd.DataFrame({
            "feature":names,
            "importance": self.model.feature_importances_,
        }).sort_values("importance", ascending=False)
            