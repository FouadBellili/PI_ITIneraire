#!/bin/python3

__author__ = "Maxime Etienne"
__version__ = 1.0

import pandas as pd
# from acquisition.carte import Carte
from traitement.traitements import *
from traitement.analyse import *
from traitement.affichage import *

if __name__ == "__main__":
    # ---- Acquisition ----
    # carte = Carte()
    # carte.init_acquisition()
    # ---- Traitement GPS ----
    df = pd.read_csv("data_Grand_Balade_1.csv")
    df_traite = traitement_total(df)

    affichage_total(df, df_traite)

    df_traite.to_csv("parcours_traite.csv")

    enregister_parcours_map("parcours_traite.csv")
