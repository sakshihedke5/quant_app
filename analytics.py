import numpy as np
import pandas as pd
import statsmodels.api as sm
from statsmodels.tsa.stattools import adfuller

def resample(df, freq):
    return df.resample(freq, on="timestamp").agg({
        "price": "last",
        "qty": "sum"
    }).dropna()

def hedge_ratio(y, x):
    df = pd.concat([y, x], axis=1).dropna()
    y_aligned = df.iloc[:, 0]
    x_aligned = df.iloc[:, 1]

    x_const = sm.add_constant(x_aligned)
    model = sm.OLS(y_aligned, x_const).fit()

    return model.params[1]


def spread_zscore(y, x, window=50):
    df = pd.concat([y, x], axis=1).dropna()
    y = df.iloc[:, 0]
    x = df.iloc[:, 1]

    hr = hedge_ratio(y, x)
    spread = y - hr * x

    mean = spread.rolling(window).mean()
    std = spread.rolling(window).std()

    z = (spread - mean) / std
    return spread, z

def rolling_corr(y, x, window=50):
    return y.rolling(window).corr(x)

def adf_test(series):
    stat, pval, *_ = adfuller(series.dropna())
    return stat, pval
