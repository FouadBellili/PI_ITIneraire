import numpy as np
import math




# u = np.array([0.2075416544869921,-0.24057293189125986,-0.06328558900906167])
# v = np.array([-0.983076,0.262727,-0.023546])

def normalize(a):
    return a /np.linalg.norm(a)

u = np.array([0.20140309850920785,-0.03390821397252265,0.19073370359543992])
v = np.array([-0.9761219999999999,-0.053436,-0.290665])

lat = 49.38424486666667
long = 1.06876165

proju = (np.dot(u, v) / np.linalg.norm(v)**2) * v
up = u - proju
unorme = np.linalg.norm(u) * (up / np.linalg.norm(up))
troisiemeaxe = np.cross(unorme, v)

lat = np.radians(lat)
lon = np.radians(long)

matrice_rotation = np.array([
        [-np.sin(lat)*np.cos(lon), -np.sin(lon), -np.cos(lat)*np.cos(lon)],
        [-np.sin(lat)*np.sin(lon),  np.cos(lon), -np.cos(lat)*np.sin(lon)],
        [ np.cos(lat),              0,           -np.sin(lat)]
    ])

unorme = normalize(unorme)
troisiemeaxe = normalize(troisiemeaxe)
v = normalize(v)
print(unorme, troisiemeaxe, v)
matrice_repere = np.array([unorme, troisiemeaxe, v])

nouveau_repere = matrice_rotation@matrice_repere

print("la")
print(matrice_rotation@np.array([-0.98, -0.053, -0.29]))

for i in range(3):
    print(nouveau_repere[:,i])



