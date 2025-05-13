from scipy.stats import norm
from datetime import datetime
import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
from typing import Tuple

__all__ = ["traitement_total"]

def premier_traitement(vit):
    res = []
    moyenne_vit = np.mean(vit)
    for i in range(len(vit)):
        if vit[i] >= 10 * moyenne_vit:
            res.append(i)
    return res

def haversine(lat1, lon1, lat2, lon2, earth_radius=6371):
    lat1, lon1, lat2, lon2 = np.radians([lat1, lon1, lat2, lon2])

    a = np.sin((lat2-lat1)/2.0)**2 + np.cos(lat1) * np.cos(lat2) * np.sin((lon2-lon1)/2.0)**2
    km = earth_radius * 2 * np.arcsin(np.sqrt(a))
    m = km * 1000
    return m

def traitement_point_aberrant(df, seuil_prob=0.05):
    time_column = 'Timestamp' if 'Timestamp' in df.columns else 'UTC'
    
    if time_column == 'UTC' and df['UTC'].dtype == object:
        df['UTC'] = pd.to_datetime(df['UTC'])

    distances = [
        haversine(df["Latitude"][i], df["Longitude"][i],
                  df["Latitude"][i+1], df["Longitude"][i+1])
        for i in range(len(df[time_column]) - 1)
    ]

    temps = [
        (df[time_column][i+1] - df[time_column][i]).total_seconds()
        if hasattr(df[time_column][i+1] - df[time_column][i], "total_seconds")
        else df[time_column][i+1] - df[time_column][i]
        for i in range(len(df[time_column]) - 1)
    ]

    vitesses = np.array([
        d / t if t != 0 else 0
        for d, t in zip(distances, temps)
    ])
    
    indices_a_ignorer = premier_traitement(vitesses)
    distances_filtrees_v1 = [d for i, d in enumerate(distances) if i not in indices_a_ignorer]
    vitesses_filtrees_v1 = [v for i, v in enumerate(vitesses) if i not in indices_a_ignorer]
    
    mu = np.mean(vitesses_filtrees_v1)
    sigma = np.std(vitesses_filtrees_v1)
    prob_vitesses = norm.pdf(vitesses, mu, sigma)
    
    indices_enleves = [i+1 for i, (v, p) in enumerate(zip(vitesses, prob_vitesses)) if ((p <= seuil_prob) and (v > 1))]
    vitesses_filtrees_v2 = [v for i, v in enumerate(vitesses_filtrees_v1) if i not in indices_enleves]
    distances_filtrees_v2 = [d for i, d in enumerate(distances_filtrees_v1) if i not in indices_enleves]
    
    plt.plot(vitesses)
    indices_affichage = [i-1 for i in indices_enleves]
    plt.scatter(indices_enleves, vitesses[indices_affichage], color='red', label='Valeurs éliminées')
    plt.legend()
    plt.show()
    
    return indices_enleves, distances_filtrees_v2, vitesses_filtrees_v2

def nettoyage_dataset_2(df, seuil_prob=0.05):
    indices_enleves, d, v = traitement_point_aberrant(df, seuil_prob)
    
    if not indices_enleves:
        return df.copy()

    # Création d'une copie pour interpolation
    df_interpole = df.copy()
    # Mise à NaN des points aberrants
    colonnes_a_interpoler = ['Latitude', 'Longitude']
    for col in colonnes_a_interpoler:
        df_interpole.loc[indices_enleves, col] = np.nan
    # Interpolation linéaire sur les colonnes choisies
    df_interpole[colonnes_a_interpoler] = df_interpole[colonnes_a_interpoler].interpolate(method='linear')
    afficher_post_traitement(df, indices_enleves)
    return df_interpole, d, v


ERREUR_STATIQUE_LATITUDE =-2.885505986799034e-05
ERREUR_STATIQUE_LONGITUDE =-1.7819133444287528e-05

def enlever_erreur_statique(df, erreur_lat = ERREUR_STATIQUE_LATITUDE, erreur_long = ERREUR_STATIQUE_LONGITUDE):
    for i in range(len(df["Latitude"])):
        df.at[i, "Latitude"] += erreur_lat
        df.at[i, "Longitude"] += erreur_long

def traitement_total(path : str):
    df = pd.read_csv(path)
    df2, d, v = nettoyage_dataset_2(df)
    enlever_erreur_statique(df2)
    afficher_parcours(df, df2)
    print("distance =", np.sum(d), " mètres.")
    print("vitesse moyenne =", np.mean(v)*3.6, " km / h.")
    return df2


def calculer_pas_distance_vitesse(d, v):
    pas_distance = d / 0.65 
    coef_vitesse = (VITESSE_MARCHE_MOYENNE_HOMME / v)
    return pas_distance * coef_vitesse

def calculer_norme_vecteur_acc(df):
    x = df["Accel X"].values
    y = df["Accel Y"].values
    z = df["Accel Z"].values
    return np.sqrt(x**2 + y**2 + z**2)

def filtrer_signal(signal, fs, fc=3):
    # Filtre passe-bas de Butterworth, ordre 4
    b, a = butter(N=4, Wn=fc/(fs/2), btype='low')
    return filtfilt(b, a, signal)

def calculer_nb_pas_IMU_stat(df, fs=12.5):  #fs:fréquence d'échantillonnage en Hz
    #1.Calcul norme
    norme = calculer_norme_vecteur_acc(df)

    #2.Filtrage passe-bas (Butterworth)
    norme_filtrée = filtrer_signal(norme, fs, fc=3)

    #3.Paramètres statistiques
    moyenne = np.mean(norme_filtrée)
    std = np.std(norme_filtrée)
    seuil = moyenne + 1.0 * std  #k = 1.0

    #4.Détection des pics
    distance_min = int(0.3 * fs)  #300 ms minimal entre deux pics
    pics, _ = find_peaks(norme_filtrée, height=seuil, distance=distance_min)

    return len(pics)


def calculer_pas_total(df, d, v, coef = 0.5):
    pas_imu = calculer_nb_pas_IMU_stat(df)
    pas_dv = calculer_pas_distance_vitesse(d,v)
    return (((1 - coef)*pas_imu) + coef * pas_dv)