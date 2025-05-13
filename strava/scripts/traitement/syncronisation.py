def syncronisation(df_gps: pd.DataFrame, df_imu: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame]:
    df_gps['UTC'] = pd.to_datetime(df_gps['UTC'], utc=True, errors='raise')
    df_imu['UTC'] = pd.to_datetime(df_imu['Timestamp'], utc=True, errors='raise')

    # Exact UTC-based merge
    merged = pd.merge(df_gps, df_imu, on='UTC', suffixes=('_imu', '_gps'))

    # Extract and rename
    df_gps_sync = merged[['UTC', 'Latitude_gps', 'Longitude_gps']].rename(
        columns={'Latitude_gps': 'Latitude', 'Longitude_gps': 'Longitude'}
    )
    df_imu_sync = merged[['UTC', 'Latitude_imu', 'Longitude_imu']].rename(
        columns={'Latitude_imu': 'Latitude', 'Longitude_imu': 'Longitude'}
    )

    return df_gps_sync, df_imu_sync