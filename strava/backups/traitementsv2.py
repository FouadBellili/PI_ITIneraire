import pandas as pd
import numpy as np
from typing import List, Tuple

from scipy.stats import norm

__all__ = ["traitement_total", "detecter_colonne_temps", "haversine"]

def haversine(lat1: float, lon1: float, lat2: float, lon2: float, rayon_terre_km: int = 6371) -> float:
    lat1, lon1, lat2, lon2 = np.radians([lat1, lon1, lat2, lon2])
    a = np.sin((lat2 - lat1) / 2.0) ** 2 + np.cos(lat1) * np.cos(lat2) * np.sin((lon2 - lon1) / 2.0) ** 2
    distance_km = rayon_terre_km * 2 * np.arcsin(np.sqrt(a))
    return distance_km * 1000

def detecter_colonne_temps(df: pd.DataFrame) -> str:
    colonne_temps = 'Timestamp' if 'Timestamp' in df.columns else 'UTC'
    if colonne_temps == 'UTC' and df['UTC'].dtype == object:
        df['UTC'] = pd.to_datetime(df['UTC'])
    return colonne_temps

def indices_outliers_bruts(vitesses: np.ndarray, seuil_ratio: float = 10.0) -> List[int]:
    moyenne_vitesse = np.mean(vitesses)
    return [i for i, v in enumerate(vitesses) if v >= seuil_ratio * moyenne_vitesse]

def indices_outliers_statistiques(vitesses: np.ndarray, mu: float, sigma: float, seuil_prob: float = 0.05) -> List[int]:
    probabilites = norm.pdf(vitesses, mu, sigma)
    return [i+1 for i, (v, p) in enumerate(zip(vitesses, probabilites)) if p <= seuil_prob and v > 1]

def detecter_points_aberrants(df: pd.DataFrame, seuil_prob: float = 0.05) -> List[int]:
    colonne_temps = detecter_colonne_temps(df)

    distances = [
        haversine(df["Latitude"][i], df["Longitude"][i], df["Latitude"][i+1], df["Longitude"][i+1])
        for i in range(len(df[colonne_temps]) - 1)
    ]

    temps = [
        (df[colonne_temps][i+1] - df[colonne_temps][i]).total_seconds()
        if hasattr(df[colonne_temps][i+1] - df[colonne_temps][i], "total_seconds")
        else df[colonne_temps][i+1] - df[colonne_temps][i]
        for i in range(len(df[colonne_temps]) - 1)
    ]

    vitesses = np.array([d / t if t > 0 else 0 for d, t in zip(distances, temps)])
    indices_bruts = indices_outliers_bruts(vitesses)
    vitesses_filtrees = [v for i, v in enumerate(vitesses) if i not in indices_bruts]

    mu, sigma = np.mean(vitesses_filtrees), np.std(vitesses_filtrees)
    indices_stats = indices_outliers_statistiques(vitesses, mu, sigma, seuil_prob)

    return indices_stats, vitesses

def interpolation_aberrants(df: pd.DataFrame, seuil_prob: float = 0.05) -> pd.DataFrame:
    indices_supprimes, vitesses = detecter_points_aberrants(df, seuil_prob)

    if not indices_supprimes:
        return df.copy()

    df_interpole = df.copy()
    colonnes = ['Latitude', 'Longitude']
    df_interpole.loc[indices_supprimes, colonnes] = np.nan
    df_interpole[colonnes] = df_interpole[colonnes].interpolate(method='linear')

    return df_interpole, indices_supprimes, vitesses

ERREUR_STATIQUE_LATITUDE = -2.885505986799034e-05
ERREUR_STATIQUE_LONGITUDE = -1.7819133444287528e-05

def corriger_erreur_statique(df: pd.DataFrame,
                             erreur_lat: float = ERREUR_STATIQUE_LATITUDE,
                             erreur_long: float = ERREUR_STATIQUE_LONGITUDE) -> None:
    df["Latitude"] += erreur_lat
    df["Longitude"] += erreur_long

def traitement_total(df: pd.DataFrame):
    df_copie = df.copy(deep=True)
    df_nettoye, indices_supprimes, vitesses = interpolation_aberrants(df_copie)
    corriger_erreur_statique(df_nettoye)
    return df_nettoye, indices_supprimes, vitesses