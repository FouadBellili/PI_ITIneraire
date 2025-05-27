import numpy as np
import pandas as pd
from scipy.signal import butter, filtfilt, find_peaks
from traitements import detecter_colonne_temps, haversine

def norme_vecteur_acc(df: pd.DataFrame) -> np.ndarray:
    return np.sqrt(df["Accel X"]**2 + df["Accel Y"]**2 + df["Accel Z"]**2)

def filtrer_signal(signal: np.ndarray, fs: float, fc: float = 3.0) -> np.ndarray:
    b, a = butter(N=4, Wn=fc/(fs/2), btype='low')
    return filtfilt(b, a, signal)

def compter_pas_par_IMU(df: pd.DataFrame, fs: float = 12.5) -> int:
    acc_norme = norme_vecteur_acc(df)
    acc_filtrée = filtrer_signal(acc_norme, fs)

    moyenne, std = np.mean(acc_filtrée), np.std(acc_filtrée)
    seuil = moyenne + 1.0 * std
    distance_min = int(0.3 * fs)

    pics, _ = find_peaks(acc_filtrée, height=seuil, distance=distance_min)
    return len(pics)

def estimer_pas_par_distance_vitesse(distance: float, vitesse: float) -> float:
    VITESSE_MARCHE_MOYENNE = 4.5
    longueur_moyenne_pas = 0.65

    pas_distance = distance / longueur_moyenne_pas
    facteur_vitesse = VITESSE_MARCHE_MOYENNE / vitesse
    return pas_distance * facteur_vitesse

def moyenne_nb_pas(df: pd.DataFrame, distance: float, vitesse: float, coef: float = 0.5) -> float:
    pas_imu = compter_pas_par_IMU(df)
    pas_dist_vitesse = estimer_pas_par_distance_vitesse(distance, vitesse)
    return (1 - coef) * pas_imu + coef * pas_dist_vitesse
 
def calculer_distance(df: pd.DataFrame) -> float:
    time_column = detecter_colonne_temps(df)
    return sum(
        haversine(df["Latitude"][i], df["Longitude"][i],
                  df["Latitude"][i+1], df["Longitude"][i+1])
        for i in range(len(df[time_column]) - 1)
    )

def calculer_vitesse(df: pd.DataFrame) -> float:
    time_column = detecter_colonne_temps(df)
    temps = [
        (df[time_column][i+1] - df[time_column][i]).total_seconds()
        for i in range(len(df[time_column]) - 1)
    ]
    distances = [
        haversine(df["Latitude"][i], df["Longitude"][i],
                  df["Latitude"][i+1], df["Longitude"][i+1])
        for i in range(len(df[time_column]) - 1)
    ]
    vitesses = np.array([d / t if t != 0 else 0 for d, t in zip(distances, temps)])
    return np.mean(vitesses) * 3.6

def calculer_pas(df: pd.DataFrame) -> float:
    distance = calculer_distance(df)
    vitesse = calculer_vitesse(df)
    return moyenne_nb_pas(df, distance, vitesse)