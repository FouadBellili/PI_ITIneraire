import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

class ComparaisonParcours:
    """
    Classe permettant la comparaison d'un ensemble de parcours
    [parcour_ref1, parcour_gps1, parcour_ref2, parcour_gps2]
    """
    def __init__(self, nom , *parcours):
        self._nom = nom
        self._les_parcours = []
        for parcour in parcours:
            self.ajouter_parcour(parcour)
    
    def __len__(self):
        return len(self._les_parcours)

    def ajouter_parcour(self, parcour : pd.DataFrame):
        """
        
        """
        if isinstance(parcour, pd.DataFrame):
            self._les_parcours.append(parcour)
        else:
            raise TypeError("Erreur : L'élément à ajouter n'est pas un Parcour.")
    
    def _corriger_parcour(self, parcour, seuil=1e-5):
        """
        Applique la correction des latitudes et longitudes en supprimant les points trop proches.
        """
        if "Latitude" not in parcour.columns or "Longitude" not in parcour.columns:
            return None
        
        latitude = parcour["Latitude"].values
        longitude = parcour["Longitude"].values

        corrected_latitude = [latitude[0]]
        corrected_longitude = [longitude[0]]

        for i in range(1, len(latitude)):
            dist = np.sqrt((latitude[i] - corrected_latitude[-1]) ** 2 + (longitude[i] - corrected_longitude[-1]) ** 2)
            if dist >= seuil:
                corrected_latitude.append(latitude[i])
                corrected_longitude.append(longitude[i])

        return pd.DataFrame({"Latitude": corrected_latitude, "Longitude": corrected_longitude})

    def plot_parcours(self, nom):
        """
        Affiche tous les parcours superposés sur une même figure après correction.
        """
        if len(self) % 2 != 0:
            raise IndexError("Les parcours doivent être chargés 2 à 2.")
        
        plt.figure(figsize=(10, 8))

        for i in range(0, len(self), 2):
            p1 = self._corriger_parcour(self._les_parcours[i])
            p2 = self._corriger_parcour(self._les_parcours[i + 1])
            
            plt.plot(p1["Longitude"], p1["Latitude"], marker="o", linestyle="-", alpha=0.7, label=f"REF{i+1}")
            plt.plot(p2["Longitude"], p2["Latitude"], marker="+", linestyle="-", alpha=0.7, label=f"GPS{i+1}")

        plt.xlabel("Longitude")
        plt.ylabel("Latitude")
        plt.title(nom)
        plt.legend()
        plt.grid(True, linestyle="--", alpha=0.5)
        plt.gca().set_facecolor("white")
    
    def afficher_parcours(self):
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
        
    def enlever_erreur_statique(self, ind1, ind2):
        e1, e2 = self.DADerreur_statique(ind1, ind2)
        self._les_parcours[ind2]["Latitude"] += e1
        self._les_parcours[ind2]["Longitude"] += e2
        return self._les_parcours[ind2]

    def syncronisation(self, p1 : int, p2 : int) -> None:
        data1 = self._les_parcours[p1]
        data2 = self._les_parcours[p2]

        data1['UTC'] = pd.to_datetime(data1['UTC'], utc=True, errors='raise')
        data2['UTC'] = pd.to_datetime(data2['UTC'], utc=True, errors='raise')

        # Exact UTC-based merge
        merged = pd.merge(data1, data2, on='UTC', suffixes=('_1', '_2'))

        # Extract and rename
        self._les_parcours[p1] = merged[['UTC', 'Latitude_1', 'Longitude_1']].rename(
            columns={'Latitude_1': 'Latitude', 'Longitude_1': 'Longitude'})
        self._les_parcours[p2] = merged[['UTC', 'Latitude_2', 'Longitude_2']].rename(
            columns={'Latitude_2': 'Latitude', 'Longitude_2': 'Longitude'})
        
    def calculer_erreur_statique_globale(self):
        if len(self) % 2 != 0:
            raise IndexError("Les parcours doivent être chargés 2 à 2.")
        
        erreurs = []
        for i in range(0, len(self), 2):
            i1, i2 = i, i + 1
            self.syncronisation(i1, i2)
            erreurs.append(self.DADerreur_statique(i1, i2))

        df_erreurs = pd.DataFrame(erreurs, columns=("erreur_lat", "erreur_long"))
        return df_erreurs["erreur_lat"].mean(), df_erreurs["erreur_long"].mean()

    def corriger_erreur_statique_globale(self):
        erreur_lat, erreur_long = self.calculer_erreur_statique_globale()

        for i in range(0, len(self), 2):
            self._les_parcours[i + 1]["Latitude"] += erreur_lat
            self._les_parcours[i + 1]["Longitude"] += erreur_long

if __name__ == "__main__":
    data1_ref = pd.read_csv("data/GR11_2/boucle1_dumont/boucle1_dumont_gps.csv")
    data2_ref = pd.read_csv("data/GR11_2/boucle2_dumont/boucle2_dumont_gps.csv")
    data3_ref = pd.read_csv("data/GR11_2/boucle3_dumont/boucle3_dumont_gps.csv")
    data4_ref = pd.read_csv("data/GR11_2/boucle4_dumont/boucle4_dumont_gps.csv")
    data1_mes = pd.read_csv("data/GR11_2/data_en_csv/data_dumont_1.csv")
    data2_mes = pd.read_csv("data/GR11_2/data_en_csv/data_dumont_2.csv")
    data3_mes = pd.read_csv("data/GR11_2/data_en_csv/data_dumont_3.csv")
    data4_mes = pd.read_csv("data/GR11_2/data_en_csv/data_dumont_4.csv")

    comp1 = ComparaisonParcours("comparaison1", data1_ref, data1_mes, data2_ref, data2_mes, data3_ref, data3_mes, data4_ref, data4_mes)
    comp1.plot_parcours("Avant correction")
    comp1.corriger_erreur_statique_globale()
    comp1.plot_parcours("Après correction")
    comp1.afficher_parcours()