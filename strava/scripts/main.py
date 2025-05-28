#!/bin/python3

__author__ = "Maxime Etienne"
__version__ = 1.0

import pandas as pd
from scripts.acquisition.carte import Carte
from scripts.traitement.traitements import *
from scripts.traitement.syncronisation import *
from scripts.traitement.analyse import *
from scripts.traitement.affichage import *
from scripts.traitement.conversion import *
# from scripts.traitement.filtre_kalman import *

if __name__ == "__main__":
    # ---- Acquisition ----
    carte = Carte()
    carte.init_acquisition()
    # ---- Traitement GPS ----
    # df     = pd.read_csv("data/boucles/boucle1_dumont_gps.csv")
    # df_imu = pd.read_csv("data/boucles/boucle1_dumont_imu.csv")
    # df_traite, indices_supprimes, vitesses = traitement_total(df)
    
    # df_gps_sync, df_imu_sync = syncroniser(df_traite, df_imu)
    # # ---- Affichage ----
    # affichage_total(df, df_imu_sync, df_gps_sync, indices_supprimes, vitesses)
    # # ---- Enregistrement ----
    # df_traite.to_csv("data/boucles/parcours_traite.csv")
    # enregister_parcours_map("data/boucles/parcours_traite.csv")

    # Kalman
    #filtre_kalman