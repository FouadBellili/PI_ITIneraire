import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

class ComparaisonParcours:
    """
    Classe permettant la comparaison d'un ensemble de parcours
    """
    def __init__(self, nom , *parcours):
        self._nom = nom
        self._les_parcours = []
        for parcour in parcours:
            self.ajouter_parcour(parcour)
    
    def ajouter_parcour(self, parcour : pd.DataFrame):
        """
        
        """
        if isinstance(parcour, pd.DataFrame):
            self._les_parcours.append(parcour)
        else:
            raise TypeError("Erreur : L'élément à ajouter n'est pas un Parcour.")
    
    def _corriger_parcours(self, parcours):
        """
        Applique la correction des latitudes et longitudes en supprimant les points trop proches.
        """
        if "Latitude" not in parcours.columns or "Longitude" not in parcours.columns:
            return None
        
        latitude = parcours["Latitude"].values
        longitude = parcours["Longitude"].values

        corrected_latitude = [latitude[0]]
        corrected_longitude = [longitude[0]]
        seuil = 1e-4  # Seuil de distance pour éliminer les points trop proches

        for i in range(1, len(latitude)):
            dist = np.sqrt((latitude[i] - corrected_latitude[-1]) ** 2 + (longitude[i] - corrected_longitude[-1]) ** 2)
            if dist >= seuil:
                corrected_latitude.append(latitude[i])
                corrected_longitude.append(longitude[i])

        return pd.DataFrame({"Latitude": corrected_latitude, "Longitude": corrected_longitude})

    def plot_parcours(self):
        """
        Affiche tous les parcours superposés sur une même figure après correction.
        """
        plt.figure(figsize=(10, 8))

        for i, parcours in enumerate(self._les_parcours):
            parcours_corrige = self._corriger_parcours(parcours)
            if parcours_corrige is not None:
                plt.plot(parcours_corrige["Longitude"], parcours_corrige["Latitude"], marker="o", linestyle="-", alpha=0.7, label=f"Parcours {i+1}")
            else:
                print(f"Avertissement : Le parcours {i+1} ne contient pas les colonnes 'Latitude' et 'Longitude'.")

        plt.xlabel("Longitude")
        plt.ylabel("Latitude")
        plt.title(f"Comparaison des parcours : {self._nom}")
        plt.legend()
        plt.grid(True, linestyle="--", alpha=0.5)
        plt.gca().set_facecolor("white")  # Fond blanc
        plt.show()

    def DADerreur_statique(self, ind_parcour_ref, ind_parcour_reel):
        """
        Calcule l'erreur statique moyenne entre deux parcours en comparant
        les coordonnées GPS (latitude et longitude) point par point.

        Paramètres :
        - ind_parcour_ref : int -> Indice du parcours de référence.
        - ind_parcour_reel : int -> Indice du parcours mesuré.

        Retourne :
        - erreur_moyenne : tuple (erreur_lat, erreur_lon)
        """
        if ind_parcour_ref >= len(self._les_parcours) or ind_parcour_reel >= len(self._les_parcours):
            raise IndexError("L'un des indices fournis est hors des limites des parcours disponibles.")

        if len(self._les_parcours[ind_parcour_ref]) != len(self._les_parcours[ind_parcour_reel]):
            raise ValueError("Les fichiers CSV doivent contenir le même nombre de points.")

        latitude_ref = self._les_parcours[ind_parcour_ref]["Latitude"].values
        longitude_ref = self._les_parcours[ind_parcour_ref]["Longitude"].values
        latitude_reel = self._les_parcours[ind_parcour_reel]["Latitude"].values
        longitude_reel = self._les_parcours[ind_parcour_reel]["Longitude"].values

        erreur_stat_lat = np.mean(latitude_ref - latitude_reel)
        erreur_stat_lon = np.mean(longitude_ref - longitude_reel)

        return erreur_stat_lat, erreur_stat_lon

    def DADregression_lineaire(self, indice_x, indice_y):
        """
        Effectue une régression linéaire entre deux parcours.

        Paramètres :
        - indice_x : int -> Indice du parcours utilisé comme variable indépendante (X).
        - indice_y : int -> Indice du parcours utilisé comme variable dépendante (Y).

        Retourne :
        - slope (float) : Coefficient directeur de la régression.
        - intercept (float) : Ordonnée à l'origine.
        - R² (float) : Score de détermination (0 = pas d'explication, 1 = explication parfaite).
        """
        if indice_x >= len(self._les_parcours) or indice_y >= len(self._les_parcours):
            raise IndexError("L'un des indices fournis est hors des limites des parcours disponibles.")

        if len(self._les_parcours[indice_x]) != len(self._les_parcours[indice_y]):
            raise ValueError("Les parcours doivent contenir le même nombre de points.")

        lat_x = self._les_parcours[indice_x]["Latitude"].values.reshape(-1, 1)
        long_x = self._les_parcours[indice_x]["Longitude"].values.reshape(-1, 1)
        lat_y = self._les_parcours[indice_y]["Latitude"].values
        long_y = self._les_parcours[indice_y]["Longitude"].values

        reg_lat = LinearRegression().fit(lat_x, lat_y)
        reg_long = LinearRegression().fit(long_x, long_y)

        slope_lat = reg_lat.coef_[0]
        intercept_lat = reg_lat.intercept_
        r2_lat = reg_lat.score(lat_x, lat_y)

        slope_long = reg_long.coef_[0]
        intercept_long = reg_long.intercept_
        r2_long = reg_long.score(long_x, long_y)

        return {
            "Latitude": {"slope": slope_lat, "intercept": intercept_lat, "R²": r2_lat},
            "Longitude": {"slope": slope_long, "intercept": intercept_long, "R²": r2_long}
        }

    def enlever_erreur_statique(self, ind1, ind2):
        e1, e2 = self.DADerreur_statique(ind1, ind2)
        self._les_parcours[ind2]["Latitude"] += e1
        self._les_parcours[ind2]["Longitude"] += e2

if __name__ == "__main__":


    data1_ref = pd.read_csv("data/GR11_2/boucle1_dumont/boucle1_dumont_gps.csv")
    data2_ref = pd.read_csv("data/GR11_2/boucle2_dumont/boucle2_dumont_gps.csv")
    data3_ref = pd.read_csv("data/GR11_2/boucle3_dumont/boucle3_dumont_gps.csv")
    data4_ref = pd.read_csv("data/GR11_2/boucle4_dumont/boucle4_dumont_gps.csv")
    data1_mes = pd.read_csv("data/GR11_2/data_en_csv/data_dumont_1.csv")
    data2_mes = pd.read_csv("data/GR11_2/data_en_csv/data_dumont_2.csv")
    data3_mes = pd.read_csv("data/GR11_2/data_en_csv/data_dumont_3.csv")
    data4_mes = pd.read_csv("data/GR11_2/data_en_csv/data_dumont_4.csv")
    comp1 = ComparaisonParcours("comparaison1",data1_ref, data2_ref, data3_ref, data4_ref, data1_mes, data2_mes, data3_mes, data4_mes)
    print(len(comp1._les_parcours))