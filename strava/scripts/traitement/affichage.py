import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
import folium
import os

from traitements import traitement_total, detecter_colonne_temps
from analyse import calculer_distance, calculer_vitesse, calculer_pas, norme_vecteur_acc, filtrer_signal


def tracer_parcours(df_avant: pd.DataFrame, df_apres: pd.DataFrame) -> None:
    plt.figure(figsize=(10, 6))
    plt.plot(df_avant["Longitude"], df_avant["Latitude"], label="Avant traitement", alpha=0.5)
    plt.plot(df_apres["Longitude"], df_apres["Latitude"], label="Après traitement", color='green')
    plt.xlabel("Longitude")
    plt.ylabel("Latitude")
    plt.title("Trajectoire GPS")
    plt.legend()
    plt.grid()
    plt.axis("equal")
    plt.show()


def afficher_stats(df: pd.DataFrame) -> None:
    distance = calculer_distance(df)
    vitesse = calculer_vitesse(df)
    pas = calculer_pas(df)

    print("📏 Distance totale : {:.2f} mètres".format(distance))
    print("🚶 Vitesse moyenne : {:.2f} km/h".format(vitesse))
    print("👣 Nombre estimé de pas : {:.0f}".format(pas))


def afficher_norme_acc(df: pd.DataFrame, fs: float = 12.5) -> None:
    norme = norme_vecteur_acc(df)
    norme_filtrée = filtrer_signal(norme, fs)

    plt.figure(figsize=(12, 4))
    plt.plot(norme, alpha=0.4, label="Norme brute")
    plt.plot(norme_filtrée, label="Filtrée", linewidth=2)
    plt.title("Norme des vecteurs d'accélération")
    plt.xlabel("Échantillons")
    plt.ylabel("Accélération (m/s²)")
    plt.legend()
    plt.grid()
    plt.show()


def afficher_temps(df: pd.DataFrame) -> None:
    colonne = detecter_colonne_temps(df)
    temps = df[colonne]
    deltas = [(temps.iloc[i+1] - temps.iloc[i]).total_seconds() for i in range(len(temps)-1)]

    plt.figure(figsize=(10, 3))
    plt.plot(deltas)
    plt.title("Intervalle de temps entre points GPS")
    plt.ylabel("Secondes")
    plt.xlabel("Index")
    plt.grid()
    plt.show()


def enregister_parcours_map(file_path):
    """
    Fonction pour tracer les données GNSS d'un parcours sur une carte OpenStreetMap, enregistrée dans un fichier HTML.
    
    Arguments:
    - file_path: Le chemin du fichier CSV contenant les données GNSS.
    """
    out_path, filename = os.path.split(file_path)
    data = pd.read_csv(file_path)

    m = folium.Map(location=[data['Latitude'][0], data['Longitude'][0]], zoom_start=12)

    points = list(zip(data['Latitude'], data['Longitude']))
    folium.PolyLine(points, color="blue", weight=2.5, opacity=1).add_to(m)

    m.save(out_path + filename.replace('.csv','.html'))
    print("Carte générée")

def plot_imu_data(data : pd.DataFrame):
    """
    Lit un fichier CSV contenant les données de l'accéléromètre et du gyroscope,
    et trace les courbes en fonction du temps.
    
    Arguments:
    - data: DataFrame
    """
    try:
        # Vérifier si le fichier contient les colonnes nécessaires
        required_columns = ['Timestamp', 'Accel X', 'Accel Y', 'Accel Z', 'Gyro X', 'Gyro Y', 'Gyro Z']
        if not all(col in data.columns for col in required_columns):
            raise ValueError(f"Le fichier CSV doit contenir les colonnes suivantes : {required_columns}")
        
        # Convertir les timestamps en secondes par rapport au premier échantillon
        data['Timestamp'] -= data['Timestamp'].iloc[0]

        # Tracer les courbes de l'accéléromètre
        plt.figure(figsize=(12, 6))
        plt.subplot(2, 1, 1)
        plt.plot(data['Timestamp'], data['Accel X'], label='Accel X (g)', color='r')
        plt.plot(data['Timestamp'], data['Accel Y'], label='Accel Y (g)', color='g')
        plt.plot(data['Timestamp'], data['Accel Z'], label='Accel Z (g)', color='b')
        plt.title('Données de l\'accéléromètre')
        plt.xlabel('Temps (s)')
        plt.ylabel('Accélération (g)')
        plt.legend()
        plt.grid()

        # Tracer les courbes du gyroscope
        plt.subplot(2, 1, 2)
        plt.plot(data['Timestamp'], data['Gyro X'], label='Gyro X (dps)', color='r')
        plt.plot(data['Timestamp'], data['Gyro Y'], label='Gyro Y (dps)', color='g')
        plt.plot(data['Timestamp'], data['Gyro Z'], label='Gyro Z (dps)', color='b')
        plt.title('Données du gyroscope')
        plt.xlabel('Temps (s)')
        plt.ylabel('Vitesse angulaire (dps)')
        plt.legend()
        plt.grid()

        # Ajuster l'espacement entre les graphes
        plt.tight_layout()
        plt.show()
    
    except FileNotFoundError:
        print(f"Le fichier {csv_file} n'existe pas.")
    except ValueError as e:
        print(e)

def affichage_total(df: pd.DataFrame, df_traite : pd.DataFrame) -> None:
    tracer_parcours(df, df_traite)
    afficher_stats(df_traite)
    afficher_norme_acc(df)
    afficher_temps(df)