import math

def convert(lat, long):
    r = 6371
    theta = (90 - lat) * math.pi / 180
    phi = long * math.pi / 180
    x = r * math.sin(theta) * math.cos(phi)
    y = r * math.sin(theta) * math.sin(phi)
    z = r * math.cos(theta)
    return x, y, z
