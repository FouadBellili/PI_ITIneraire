#!/bin/python3

__author__ = "Maxime Etienne"
__version__ = 1.0

from acquisition.carte import Carte

if __name__ == "__main__":
	# ---- Acquisition ----
	carte = Carte()
	carte.init_acquisition()
	# ---- Traitement GPS ----
	
