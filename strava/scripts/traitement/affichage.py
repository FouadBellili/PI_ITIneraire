def afficher_post_traitement(df, indices_enleves):
    plt.figure(figsize=(15,15))
    plt.plot(df["Longitude"], df["Latitude"], marker="o", linestyle="-", alpha=0.3)
    plt.scatter(df["Longitude"][indices_enleves], df["Latitude"][indices_enleves],
                color='red', marker="o", s=100, edgecolor='black', label='Points éliminés', alpha=1.0)
    plt.legend()
    plt.show()

def afficher_parcours(*df):
    plt.figure(figsize=(15,15))
    for parcour in df:
        plt.plot(parcour["Longitude"], parcour["Latitude"], marker="o", linestyle="-", alpha=0.3)
    plt.show()