from math import exp

def genesis_screening(sst_c: float, shear_kt: float, humidity_pct: float,
                      vorticity_850_s: float, latitude: float) -> dict:
    """Rule-based screening score; deliberately NOT a calibrated genesis probability.

    Inputs should come from an atmospheric/ocean dataset or forecast model.
    Vorticity units are s^-1; cyclonic vorticity is expected to be positive in
    the Northern Hemisphere and negative in the Southern Hemisphere.
    """
    # Tropical cyclones generally need sufficiently warm ocean water.
    sst_score = max(0.0, min(1.0, (sst_c - 25.0) / 3.0))
    # Lower vertical wind shear is generally more favorable.
    shear_score = max(0.0, min(1.0, (25.0 - shear_kt) / 20.0))
    humidity_score = max(0.0, min(1.0, (humidity_pct - 40.0) / 40.0))
    # A rough hemisphere-aware low-level cyclonic vorticity score.
    cyclonic_vort = vorticity_850_s if latitude >= 0 else -vorticity_850_s
    vort_score = max(0.0, min(1.0, cyclonic_vort / 0.00008))
    # Cyclone genesis is uncommon very close to the equator because Coriolis
    # forcing is weak. This is a soft screening factor, not a hard boundary.
    coriolis_score = max(0.0, min(1.0, (abs(latitude) - 2.0) / 8.0))
    components = {
        "sea_surface_temperature": round(sst_score, 3),
        "low_vertical_wind_shear": round(shear_score, 3),
        "midlevel_moisture": round(humidity_score, 3),
        "cyclonic_low_level_vorticity": round(vort_score, 3),
        "coriolis_support": round(coriolis_score, 3),
    }
    weights = {"sea_surface_temperature": .25, "low_vertical_wind_shear": .25,
               "midlevel_moisture": .20, "cyclonic_low_level_vorticity": .20,
               "coriolis_support": .10}
    score = sum(components[k] * weights[k] for k in weights)
    if score >= .70:
        band = "Environment appears highly favorable"
    elif score >= .45:
        band = "Some favorable conditions"
    else:
        band = "Environment appears less favorable"
    return {
        "genesis_environment_score": round(score, 3),
        "screening_band": band,
        "inputs": {"sst_c": sst_c, "vertical_wind_shear_kt": shear_kt,
                   "midlevel_relative_humidity_pct": humidity_pct,
                   "850hpa_relative_vorticity_s-1": vorticity_850_s,
                   "latitude": latitude},
        "component_scores": components,
        "interpretation": "Rule-based environmental screening score, NOT the probability that a storm will form.",
        "limitations": [
            "Does not use a trained genesis model or live gridded atmospheric fields.",
            "Does not account fully for waves, convection, ocean heat content, or forecast uncertainty.",
            "Use official meteorological guidance for warnings and decisions."
        ]
    }
