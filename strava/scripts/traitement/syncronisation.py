import pandas as pd
from typing import Tuple

__all__ = ["syncroniser"]

def syncroniser(df_gps: pd.DataFrame, df_imu: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """
    Synchronise deux DataFrame GPS et IMU sur les timestamps GPS.

    - GPS (UTC) : format "YYYY/MM/DD - HH:MM:SS"
    - IMU (Timestamp) : timestamp Unix en secondes
    - Alignement : pour chaque timestamp GPS, associe l'échantillon IMU le plus proche.
    - Ne suffixe que les colonnes dupliquées (celle de l’IMU devient "<col>_imu"), 
      pour conserver intactes les colonnes GPS (Latitude, Longitude…).
    - Retourne deux DataFrame de même longueur : positions GPS et données IMU associées.
    """
    gps = df_gps.copy()
    imu = df_imu.copy()

    # conversion en datetime UTC
    gps['UTC'] = pd.to_datetime(
        gps['UTC'],
        format="%Y/%m/%d - %H:%M:%S",
        utc=True,
        errors='raise'
    )
    imu['UTC'] = pd.to_datetime(
        imu['Timestamp'],
        unit='s',
        utc=True,
        errors='raise'
    )

    # tri croissant
    gps.sort_values('UTC', inplace=True)
    imu.sort_values('UTC', inplace=True)

    # merge_asof : ne suffixe que les colonnes communes
    merged = pd.merge_asof(
        gps,
        imu,
        on='UTC',
        direction='nearest',
        suffixes=('', '_imu')
    )

    # extraction GPS (colonnes intactes)
    df_gps_sync = merged[['UTC', 'Latitude', 'Longitude']].reset_index(drop=True)

    # extraction IMU (UTC + tout le reste, y compris les colonnes suffixées)
    imu_cols = [c for c in merged.columns if c not in ('UTC', 'Latitude', 'Longitude')]
    df_imu_sync = merged[['UTC'] + imu_cols].reset_index(drop=True)

    return df_gps_sync, df_imu_sync
