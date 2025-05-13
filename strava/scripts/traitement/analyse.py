def haversine(lat1, lon1, lat2, lon2, earth_radius=6371):
    lat1, lon1, lat2, lon2 = np.radians([lat1, lon1, lat2, lon2])

    a = np.sin((lat2-lat1)/2.0)**2 + np.cos(lat1) * np.cos(lat2) * np.sin((lon2-lon1)/2.0)**2
    km = earth_radius * 2 * np.arcsin(np.sqrt(a))
    m = km * 1000
    return m

def calculer_distance(df) -> int:
	distances = [
        haversine(df["Latitude"][i], df["Longitude"][i],
                  df["Latitude"][i+1], df["Longitude"][i+1])
        for i in range(len(df[time_column]) - 1)
    ]
	return np.sum(distances)

def calculer_vitesse(df) -> int:
	temps = [
        (df[time_column][i+1] - df[time_column][i]).total_seconds()
        if hasattr(df[time_column][i+1] - df[time_column][i], "total_seconds")
        else df[time_column][i+1] - df[time_column][i]
        for i in range(len(df[time_column]) - 1)
    ]
	distances = [
        haversine(df["Latitude"][i], df["Longitude"][i],
                  df["Latitude"][i+1], df["Longitude"][i+1])
        for i in range(len(df[time_column]) - 1)
    ]
	vitesses = np.array([
        d / t if t != 0 else 0
        for d, t in zip(distances, temps)
    ])
	return np.mean(vitesses)*3.6


def calculer_pas(df) -> int:
	VITESSE_MARCHE_MOYENNE_HOMME = 4.5
	d = calculer_distance(df)
	v = calculer_vitesse(df)
	pas_distance = d / 0.65 
	coef_vitesse = (VITESSE_MARCHE_MOYENNE_HOMME / v)
	return pas_distance * coef_vitesse