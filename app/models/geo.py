import math
EARTH_RADIUS_KM = 6371.0088

def haversine_km(lat1, lon1, lat2, lon2):
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dlat, dlon = math.radians(lat2-lat1), math.radians(lon2-lon1)
    a = math.sin(dlat/2)**2 + math.cos(p1)*math.cos(p2)*math.sin(dlon/2)**2
    return 2*EARTH_RADIUS_KM*math.asin(min(1, math.sqrt(a)))

def destination(lat, lon, bearing_deg, distance_km):
    ang, b = distance_km/EARTH_RADIUS_KM, math.radians(bearing_deg)
    p1, l1 = math.radians(lat), math.radians(lon)
    p2 = math.asin(math.sin(p1)*math.cos(ang)+math.cos(p1)*math.sin(ang)*math.cos(b))
    l2 = l1+math.atan2(math.sin(b)*math.sin(ang)*math.cos(p1), math.cos(ang)-math.sin(p1)*math.sin(p2))
    return math.degrees(p2), (math.degrees(l2)+540)%360-180

def bearing_deg(lat1, lon1, lat2, lon2):
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dl = math.radians(lon2-lon1)
    y = math.sin(dl)*math.cos(p2)
    x = math.cos(p1)*math.sin(p2)-math.sin(p1)*math.cos(p2)*math.cos(dl)
    return (math.degrees(math.atan2(y,x))+360)%360
