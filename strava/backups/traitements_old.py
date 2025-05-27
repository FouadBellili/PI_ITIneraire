from scipy.stats import norm
from datetime import datetime
import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
from typing import Tuple

__all__ = ["traitement_total"]

def premier_traitement(vit):
    """
    l'objectif de cette fonction est d'enlever les vitesses trop aberrantes pour pourvoir faire un
    traitement plus fin derriere sans que le modele soit trop mauvais a cause des points trop mauvais.
    Pour cela, on supprime les points dont la norme de la vitesse est supérieur a 10 fois la moyenne
    """
    res = []
    moyenne_vit = np.mean(vit)
    for i in range(len(vit)):
        if vit[i] >= 10 * moyenne_vit:
            res.append(i)
    return res

def haversine(lat1, lon1, lat2, lon2, earth_radius=6371):
    """
    calcule la distance entre deux points consécutifs avec leur lat et long respective sans approximé le sphere a
    un planisphere
    """
    lat1, lon1, lat2, lon2 = np.radians([lat1, lon1, lat2, lon2])
    a = np.sin((lat2-lat1)/2.0)**2 + np.cos(lat1) * np.cos(lat2) * np.sin((lon2-lon1)/2.0)**2
    km = earth_radius * 2 * np.arcsin(np.sqrt(a))
    m = km * 1000
    return m

def extraire_temps(df):
    """
    permet de comparer les données prix pas le téléphone et le gps, car la colonne de timestamp n'a pas
    le meme non. Ce traitement permet de savoir quel est le nom de cette colonne dans un dataset df donné
    """
    time_column = 'Timestamp' if 'Timestamp' in df.columns else 'UTC'
    
    if time_column == 'UTC' and df['UTC'].dtype == object:
        df['UTC'] = pd.to_datetime(df['UTC'])
    return time_column

def traitement_point_aberrant(df, seuil_prob=0.05):
    """
    cette fonction prend en entrée un df et un seuil de probabilité.
    Elle calcule les distances et le temps entre chaque points, pour calculer finalement
    la vitesse moyenne entre chaque point.
    Elle construit ensuite une fonction de répartition gaussiene basé sur la moyenne et l'ecart type
    des vitesses. Les indices des points dont la vitesse a une probabilité sur le modele
    inférieure au seuil donné en entrée sont retournés comme des indices aberrant. Cela permet d'eleminer
    statistiquement les points aberrants
    """
    time_column = extraire_temps(df)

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
    """
    Cette fonction remplace les points dont l'indice est dans les indices aberrant par une interpolation
    lineaire avec les points conservés.
    """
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
    """
    Cette fonction enleve pour chaque point d'un df les erreurs statiques de lat et de long calculé sur
    datasets précédents
    """
    for i in range(len(df["Latitude"])):
        df.at[i, "Latitude"] += erreur_lat
        df.at[i, "Longitude"] += erreur_long

def traitement_total(path : str):
    """
    Cette fonction permet de traiter totalement un jeu de donnée csv avec les étapes suivantes :
    -le lire et le stocké dans df
    -enlevé les points aberrants et les remplacer par une interpolation linéaire avec nettoyage_dataset_2
    -afficher le parcours corrigés et l'ancien parcours
    -afficher la distance et la vitesses calculer
    -retourne le dataset corrigé
    (tu peux ajouter un print du nombre de pas en si tu veux, regarde comment utiliser la fonction)
    """
    df = pd.read_csv(path)
    df2, d, v = nettoyage_dataset_2(df)
    enlever_erreur_statique(df2)
    afficher_parcours(df, df2) # A enlever
    print("distance =", np.sum(d), " mètres.")
    print("vitesse moyenne =", np.mean(v)*3.6, " km / h.")
    return df2



def calculer_norme_vecteur_acc(df):
    """
    Cette fonction calcule la norme 2 de chaque vecteur acceleration d'un df, et retourne une liste de ces valeurs
    """
    x = df["Accel X"].values
    y = df["Accel Y"].values
    z = df["Accel Z"].values
    return np.sqrt(x**2 + y**2 + z**2)

def filtrer_signal(signal, fs, fc=3):
    """
    Cette fonction fait un filtre passe bande pour enlever du bruit dans les nombreuses valeurs de
    l'accelerometre, pour faire un traitement qui est plus significatif
    """
    # Filtre passe-bas de Butterworth, ordre 4
    b, a = butter(N=4, Wn=fc/(fs/2), btype='low')
    return filtfilt(b, a, signal)

def calculer_nb_pas_IMU_stat(df, fs=12.5):  #fs:fréquence d'échantillonnage en Hz
    """
    Cette fonction calcule le nombre de pas a partir des données de l'IMU.
    Elle calcule les normes et les filtres
    Par la suite, elle compte le nombre de pic sur la norme des accelerations
    que nous considérons ici comme correspondante au nombre de pas, et le retourne
    """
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

def calculer_pas_distance_vitesse(d, v) -> int:
    """
    Cette fonction calcule le nombre de pas uniquement a partir de la distance et de la vitesse
    On considere pour cela une taille de pas moyen, puis que plus la vitesses est élevée,
    plus les pas sont grands et donc moins nombreux
    """
    VITESSE_MARCHE_MOYENNE_HOMME = 4.5
    pas_distance = d / 0.65 
    coef_vitesse = (VITESSE_MARCHE_MOYENNE_HOMME / v)
    return pas_distance * coef_vitesse

def calculer_pas_total(df, d, v, coef = 0.5):
    """
    Cette fonction fait une moyenne entre le nombre de pas calculer par la vitesse et la distance
    et le nombre de pas calculer par l'IMU
    """
    pas_imu = calculer_nb_pas_IMU_stat(df)
    pas_dv = calculer_pas_distance_vitesse(d,v)
    return (((1 - coef)*pas_imu) + coef * pas_dv)
