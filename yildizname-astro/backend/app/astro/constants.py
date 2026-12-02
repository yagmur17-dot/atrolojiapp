"""Turkish labels for Kerykeion identifiers."""

SIGNS_TR = {
    "Ari": "Koç",
    "Tau": "Boğa",
    "Gem": "İkizler",
    "Can": "Yengeç",
    "Leo": "Aslan",
    "Vir": "Başak",
    "Lib": "Terazi",
    "Sco": "Akrep",
    "Sag": "Yay",
    "Cap": "Oğlak",
    "Aqu": "Kova",
    "Pis": "Balık",
}

POINTS_TR = {
    "Sun": "Güneş",
    "Moon": "Ay",
    "Mercury": "Merkür",
    "Venus": "Venüs",
    "Mars": "Mars",
    "Jupiter": "Jüpiter",
    "Saturn": "Satürn",
    "Uranus": "Uranüs",
    "Neptune": "Neptün",
    "Pluto": "Plüton",
    "Chiron": "Kiron",
    "Mean_Lilith": "Lilith",
    "True_North_Lunar_Node": "Kuzey Ay Düğümü",
    "Mean_North_Lunar_Node": "Kuzey Ay Düğümü",
    "True_Node": "Kuzey Ay Düğümü",
    "Mean_Node": "Kuzey Ay Düğümü",
    "Ascendant": "Yükselen",
    "Medium_Coeli": "Tepe Noktası (MC)",
    "Descendant": "Alçalan",
    "Imum_Coeli": "Dip Noktası (IC)",
}

ASPECTS_TR = {
    "conjunction": "Kavuşum",
    "opposition": "Karşıt",
    "trine": "Üçgen",
    "square": "Kare",
    "sextile": "Altmışlık",
}

# Main aspects we expose; weights are a simple harmony indicator for synastry.
ASPECT_WEIGHTS = {
    "conjunction": 1,
    "trine": 2,
    "sextile": 1,
    "square": -1,
    "opposition": -1,
}

HOUSE_KEYS = [
    "first_house", "second_house", "third_house", "fourth_house",
    "fifth_house", "sixth_house", "seventh_house", "eighth_house",
    "ninth_house", "tenth_house", "eleventh_house", "twelfth_house",
]

HOUSE_NAME_TO_NUMBER = {
    "First_House": 1, "Second_House": 2, "Third_House": 3, "Fourth_House": 4,
    "Fifth_House": 5, "Sixth_House": 6, "Seventh_House": 7, "Eighth_House": 8,
    "Ninth_House": 9, "Tenth_House": 10, "Eleventh_House": 11, "Twelfth_House": 12,
}

PLANET_KEYS = [
    "sun", "moon", "mercury", "venus", "mars",
    "jupiter", "saturn", "uranus", "neptune", "pluto",
]

# Optional points; key names differ between Kerykeion versions, first match wins.
NODE_KEYS = ["true_north_lunar_node", "mean_north_lunar_node", "true_node", "mean_node"]
EXTRA_KEYS = ["chiron", "mean_lilith"]

# Points that depend on an exact birth time.
TIME_SENSITIVE_POINTS = {"Ascendant", "Medium_Coeli", "Descendant", "Imum_Coeli"}

HOUSE_SYSTEMS = {
    "P": "Placidus",
    "W": "Whole Sign (Tam Burç)",
    "K": "Koch",
    "E": "Eşit Ev",
}
