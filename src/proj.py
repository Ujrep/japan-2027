import math
LON0, LON1, LAT0 = 134.4, 140.6, 37.6
W, H = 700, 513
K = W / (LON1 - LON0)                     # px per degree of longitude
def merc(lat): return math.degrees(math.asinh(math.tan(math.radians(lat))))
def mx(lon): return (lon - LON0) * K
def my(lat): return (merc(LAT0) - merc(lat)) * K
def inv_lat(y): return math.degrees(math.atan(math.sinh(math.radians(merc(LAT0) - y / K))))
LAT1 = inv_lat(H)
# Kansai close-up
S, ILON, ILON1, ILAT, ILAT1, IX, IY = 2.05, 134.6, 136.05, 35.1, 34.15, 8, 130
IW, IH = round((mx(ILON1) - mx(ILON)) * S, 1), round((my(ILAT1) - my(ILAT)) * S, 1)
