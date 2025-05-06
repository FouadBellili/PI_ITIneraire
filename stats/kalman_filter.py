from filterpy.kalman import KalmanFilter
from numpy as np
from scipy.spatial.transform import Rotation as R


def normalize(v):
    return v / np.linalg.norm(v)

def R_body_to_NED(accel, mag):
    g_b = normalize(accel)
    m_b = normalize(mag)

    z_n = -g_b
    m_proj = m_b - np.dot(m_b, g_b) * g_b

    x_n = normalize(m_proj)
    y_n = np.cross(z_n, x_n)

    R_body_to_NED = np.column_stack((x_n,y_n,z_n))
    return R_body_to_NED


def R_NED_to_earth(lat_deg, lon_deg):
    lat = np.radian(lat_deg)
    lon = np.radian(lon_deg)

    R_NED_to_earth = np.array([
        [-np.sin(lat)*np.cos(lon), -np.sin(lon), -np.cos(lat)*np.cos(lon)],
        [-np.sin(lat)*np.sin(lon), np.cos(lon), -np.cos(lat)*np.sin(lon)],
        [np.cos(lat), 0, -np.sin(lat)]
    ])

    return R_NED_to_earth


def R_body_to_earth(accel,mag,lat,lon):
    R_body_to_NED = R_body_to_NED(accel, mag)
    R_NED_to_earth = R_NED_to_earth(lat,lon)

    R_body_to_earth = R_NED_to_earth @ R_body_to_NED

    return R_body_to_earth

def update_orientation(accel, mag, lat_deg, lon_deg, gyro, dt):
    
    R_body_to_earth = R_body_to_earth(accel, mag, lat_deg, lon_deg)
    
    q_current = R.from_matrix(R_body_to_earth)
    angle = np.linalg.norm(gyro) * dt

    