def calculate_aqi_details(pm25):
    """
    Calculates US EPA Air Quality Index (AQI) and category from PM2.5 concentration.
    """
    breakpoints = [
        (0.0, 12.0, 0, 50, "Good", "Air quality is satisfactory, and air pollution poses little or no risk.", "#10b981"),
        (12.1, 35.4, 51, 100, "Moderate", "Air quality is acceptable. However, there may be a risk for some people, particularly those who are unusually sensitive to air pollution.", "#f59e0b"),
        (35.5, 55.4, 101, 150, "Unhealthy for Sensitive Groups", "Members of sensitive groups may experience health effects. The general public is less likely to be affected.", "#f97316"),
        (55.5, 150.4, 151, 200, "Unhealthy", "Some members of the general public may experience health effects; members of sensitive groups may experience more serious health effects.", "#ef4444"),
        (150.5, 250.4, 201, 300, "Very Unhealthy", "Health alert: The risk of health effects is increased for everyone.", "#8b5cf6"),
        (250.5, 500.4, 301, 500, "Hazardous", "Health warning of emergency conditions: everyone is more likely to be affected.", "#7f1d1d")
    ]
    
    for c_low, c_high, i_low, i_high, category, desc, color in breakpoints:
        if c_low <= pm25 <= c_high:
            aqi = round(((i_high - i_low) / (c_high - c_low)) * (pm25 - c_low) + i_low)
            return {"aqi": aqi, "category": category, "description": desc, "color": color}
            
    if pm25 > 500.4:
        return {"aqi": 500, "category": "Hazardous", "description": "Extreme hazardous conditions.", "color": "#7f1d1d"}
    
    return {"aqi": 0, "category": "Unknown", "description": "Unable to determine AQI.", "color": "#6b7280"}

def generate_health_advice(pm25, age_group, condition, activity):
    """
    Generates a personalized dynamic advisory report based on AQI and user profile.
    """
    aqi_info = calculate_aqi_details(pm25)
    aqi = aqi_info["aqi"]
    cat = aqi_info["category"]
    
    # Check if user is in a sensitive group
    is_sensitive = age_group in ["child", "elderly"] or condition != "none"
    
    advice = {
        "status_summary": "",
        "activity_guideline": "",
        "protective_actions": [],
        "health_insight": ""
    }
    
    # 1. Status Summary
    if cat == "Good":
        advice["status_summary"] = "The air quality in your area is clean and safe for breathing. PM2.5 levels are low at {:.1f} µg/m³.".format(pm25)
    elif cat == "Moderate":
        advice["status_summary"] = "The air quality is moderate ({:.1f} µg/m³ PM2.5). Most individuals can proceed with daily routines, though sensitive groups should take minor precautions.".format(pm25)
    elif cat == "Unhealthy for Sensitive Groups":
        advice["status_summary"] = "The air is moderately polluted ({:.1f} µg/m³ PM2.5). Sensitive individuals (including you, based on your profile) should limit prolonged exposure.".format(pm25) if is_sensitive else "The air is moderately polluted ({:.1f} µg/m³ PM2.5). It is generally fine for healthy adults, but sensitive groups are at risk."
    elif cat == "Unhealthy":
        advice["status_summary"] = "The air quality is unhealthy ({:.1f} µg/m³ PM2.5). Everyone may begin to experience health symptoms, and sensitive groups are at high risk.".format(pm25)
    elif cat == "Very Unhealthy":
        advice["status_summary"] = "The air quality is very unhealthy ({:.1f} µg/m³ PM2.5). Significant health risks exist. Outdoor exposure should be heavily restricted.".format(pm25)
    else:
        advice["status_summary"] = "CRITICAL: The air quality is hazardous ({:.1f} µg/m³ PM2.5). Emergency health conditions are present. Avoid all outdoor activities.".format(pm25)

    # 2. Activity Guidelines based on what they plan to do
    if activity == "sports":
        if cat == "Good":
            advice["activity_guideline"] = "Perfect conditions for outdoor sports and high-intensity training. Enjoy your workout!"
        elif cat == "Moderate":
            if is_sensitive:
                advice["activity_guideline"] = "Suitable for outdoor sports, but consider reducing the intensity or duration if you experience coughing or throat irritation."
            else:
                advice["activity_guideline"] = "Good for outdoor training. No major restrictions needed."
        elif cat == "Unhealthy for Sensitive Groups":
            if is_sensitive:
                advice["activity_guideline"] = "DO NOT engage in high-intensity outdoor exercises today. Move your workout indoors or postpone it."
            else:
                advice["activity_guideline"] = "Reduce long or heavy outdoor exertion. Take frequent breaks and monitor your breathing."
        elif cat in ["Unhealthy", "Very Unhealthy", "Hazardous"]:
            advice["activity_guideline"] = "ABSOLUTELY AVOID outdoor sports. High ventilation rates during exercise will cause deep inhalation of toxic particulates. Train indoors in a filtered room."
            
    elif activity == "commute":
        if cat in ["Good", "Moderate"]:
            advice["activity_guideline"] = "Safe for commuting by walking, cycling, or public transport. No special measures needed."
        elif cat == "Unhealthy for Sensitive Groups":
            if is_sensitive:
                advice["activity_guideline"] = "If walking or cycling for your commute, wear a fitted KN95/N95 respirator and choose routes away from heavy traffic."
            else:
                advice["activity_guideline"] = "Commuting is safe, but active commuters (cyclists/walkers) should avoid breathing heavily near congested roads."
        elif cat in ["Unhealthy", "Very Unhealthy", "Hazardous"]:
            advice["activity_guideline"] = "High particulate concentration along transit routes. If you must commute, keep car windows rolled up, use internal air recirculation, and wear an N95/FFP2 mask."

    else: # Indoor working
        if cat in ["Good", "Moderate"]:
            advice["activity_guideline"] = "Safe indoor environment. You may keep windows open to ventilate."
        elif cat == "Unhealthy for Sensitive Groups":
            advice["activity_guideline"] = "Generally safe indoors. Close windows if you live near main roads to prevent particulate penetration."
        elif cat in ["Unhealthy", "Very Unhealthy", "Hazardous"]:
            advice["activity_guideline"] = "Particulates can seep indoors. Keep windows closed. If possible, run an air purifier equipped with a HEPA filter, and run your AC on recirculation mode."

    # 3. Protective Actions (List of recommendations)
    if cat == "Good":
        advice["protective_actions"] = [
            "Keep windows open to naturally ventilate your living space.",
            "Great day for outdoor recreation and ventilating bedding/clothes.",
            "No special masks or air filtration required."
        ]
    elif cat == "Moderate":
        advice["protective_actions"] = [
            "Unusually sensitive individuals should monitor for symptoms like wheezing.",
            "Ventilate your home during hours when traffic is lowest (usually mid-afternoon or late night).",
            "Keep inhalers or medications close at hand if you have asthma."
        ]
    elif cat == "Unhealthy for Sensitive Groups":
        advice["protective_actions"] = [
            "Individuals with asthma or heart conditions should avoid prolonged outdoor exposure.",
            "Close windows to block outdoor air pollution, and rely on AC or fans.",
            "Consider wearing an N95 mask if you plan to be outside near busy roads for more than 30 minutes."
        ]
    elif cat == "Unhealthy":
        advice["protective_actions"] = [
            "Wear a certified, well-fitted N95, KN95, or FFP2 respirator for any outdoor activity.",
            "Close all windows and doors. Use HEPA air purifiers inside.",
            "Avoid burning candles, vacuuming, or cooking activities that generate indoor particles."
        ]
    elif cat == "Very Unhealthy":
        advice["protective_actions"] = [
            "Minimize all outdoor trips. Only go outside if absolutely necessary.",
            "A well-fitted N95 mask is mandatory for outdoor exposure.",
            "Create a 'clean room' in your house: a room with closed windows, no combustion, and a continuous HEPA purifier."
        ]
    else: # Hazardous
        advice["protective_actions"] = [
            "Stay indoors at all costs. Keep all windows sealed.",
            "Run HEPA air purifiers at maximum speed.",
            "If you must leave the building, wear an N95 respirator. Avoid physical exertion entirely."
        ]

    # 4. Health Insight (Generative synthesis paragraph)
    insight_parts = []
    
    # Age factor
    if age_group == "child":
        insight_parts.append("Children breathe faster than adults and their lungs are still developing, making them highly vulnerable to PM2.5.")
    elif age_group == "elderly":
        insight_parts.append("Older adults are at higher risk because of natural declines in cardiovascular and respiratory function, making it harder to filter out fine dust.")
    else:
        insight_parts.append("As an adult, your body can handle brief exposure, but continuous high PM2.5 can still lead to systemic inflammation.")

    # Condition factor
    if condition == "asthma":
        insight_parts.append("With your history of Asthma, even moderate levels of PM2.5 can trigger bronchial spasms, wheezing, and irritation. Ensure your rescue inhaler is fully stocked and immediately accessible.")
    elif condition == "cardiovascular":
        insight_parts.append("Since you have a cardiovascular condition, fine particulates (PM2.5) pose a risk of entering the bloodstream and causing arterial stress. Avoid heavy physical tasks today.")
    else:
        insight_parts.append("Having no chronic respiratory or cardiac conditions means you have a higher threshold, but long-term cumulative exposure is still associated with cardiorespiratory risks.")

    # Activity and Environmental Synthesis
    if cat in ["Good", "Moderate"]:
        insight_parts.append("Today's environmental conditions are highly favorable. Seize the opportunity to engage in outdoor activities, get fresh air, and maintain a healthy active lifestyle.")
    elif cat == "Unhealthy for Sensitive Groups":
        insight_parts.append("The environmental factors (high emissions/stagnant air) have created a moderate risk envelope. If you decide to go out, monitor your body closely for symptoms like coughing, chest tightness, or throat scratchiness.")
    else:
        insight_parts.append("The combined effect of environmental stagnation (low wind, high traffic/industrial output) has resulted in severe particulate concentration. The air is toxic for immediate inhalation; protect your respiratory system aggressively today.")

    advice["health_insight"] = " ".join(insight_parts)
    
    return advice

def respond_to_chat(message, pm25, profile):
    """
    A smart simulation chatbot response logic based on current AQI prediction and user profile.
    """
    msg = message.lower().strip()
    aqi_info = calculate_aqi_details(pm25)
    aqi = aqi_info["aqi"]
    cat = aqi_info["category"]
    
    age = profile.get("age_group", "adult")
    cond = profile.get("condition", "none")
    act = profile.get("activity", "indoor")
    
    # Standard greetings
    if any(greet in msg for greet in ["hello", "hi", "hey", "greetings", "good morning", "good afternoon"]):
        return (f"Hello! I am the BreathSafe Advisor. I see our predictive model calculates an AQI of **{aqi}** ({cat}) "
                f"based on your current inputs. How can I help you navigate these conditions today?")
                
    if "mask" in msg or "respirator" in msg:
        if aqi <= 50:
            return "At the current AQI of " + str(aqi) + " (Good), masks are not necessary for anyone."
        elif aqi <= 100:
            return "For the current AQI of " + str(aqi) + " (Moderate), masks are generally not required, though highly sensitive individuals might want to carry one if commuting near gridlocked traffic."
        else:
            return f"With an AQI of **{aqi}** ({cat}), we strongly recommend wearing a fitted **N95, KN95, or FFP2 respirator** if you are going outdoors. Standard surgical or cloth masks do not filter out fine PM2.5 particulates."

    if any(w in msg for w in ["run", "jog", "exercise", "sport", "workout", "play", "gym"]):
        if aqi <= 50:
            return "Yes! It is highly recommended. The air is clean, and exercising outdoors will maximize your cardiovascular health."
        elif aqi <= 100:
            if cond != "none" or age in ["child", "elderly"]:
                return f"You can exercise, but monitor your breathing. Since your profile shows sensitive traits ({cond if cond != 'none' else age}), consider keeping workouts a bit shorter or lighter today."
            return "Yes, you can exercise outdoors. The air quality is moderate and safe for healthy adults."
        elif aqi <= 150:
            if cond != "none" or age in ["child", "elderly"]:
                return f"**No, do not exercise outdoors today.** An AQI of {aqi} is unhealthy for sensitive groups. We recommend moving your workout indoors."
            return "You can exercise, but limit long or intense outdoor sessions. If you feel any chest irritation or coughing, stop immediately."
        else:
            return f"**Absolutely not.** At an AQI of **{aqi}** ({cat}), any high-intensity outdoor exercise is hazardous. Heavy breathing will pull dangerous particulates deep into your lungs. Please exercise indoors in a room with clean, filtered air."

    if any(w in msg for w in ["window", "open", "ventilation", "fresh air", "ventilate"]):
        if aqi <= 50:
            return "Yes, you should open your windows! It's a great day to flush out indoor CO2 and allergens with fresh, clean air."
        elif aqi <= 100:
            return "You can open windows, but try to do so during times when traffic is light. If you live right next to a busy road, keeping them closed might be safer."
        else:
            return f"**Keep your windows closed.** With an AQI of **{aqi}** ({cat}), opening windows will allow toxic outdoor PM2.5 to pollute your indoor sanctuary. Rely on AC or fans, and run a HEPA air purifier if you have one."

    if any(w in msg for w in ["child", "kid", "son", "daughter", "baby", "children"]):
        if aqi <= 100:
            return "Children are safe to play outdoors under current moderate/good conditions, but always ensure they stay hydrated."
        elif aqi <= 150:
            return f"At the current AQI of **{aqi}** ({cat}), children should limit prolonged outdoor play. Their respiratory tracts are still developing and they breathe more air relative to their body weight than adults."
        else:
            return f"**Keep children indoors.** An AQI of **{aqi}** is dangerous for children. Move playtime indoors and ensure the indoor air is clean."

    if any(w in msg for w in ["elderly", "old", "parent", "grandparent"]):
        if aqi <= 100:
            return "Conditions are mostly safe, but elderly individuals with underlying heart or lung issues should pace themselves."
        else:
            return f"Elderly individuals should stay indoors. An AQI of **{aqi}** ({cat}) poses a significant threat of triggering cardiorespiratory symptoms. Keep physical exertion minimal."

    if any(w in msg for w in ["asthma", "cough", "wheez", "breath", "lungs"]):
        if cond == "asthma":
            return f"Because you marked your profile with **Asthma**, please be extremely careful. PM2.5 triggers bronchospasms. Keep your fast-acting rescue inhaler (like Albuterol) close by and avoid all heavy outdoor breathing at the current AQI of **{aqi}**."
        else:
            return f"At an AQI of **{aqi}** ({cat}), PM2.5 can irritate lung tissues. If you experience coughing, chest tightness, or wheezing, seek a clean indoor environment immediately and consult a doctor if it persists."

    # General help/information
    return (f"Based on the predicted PM2.5 of **{pm25:.1f} µg/m³** (AQI **{aqi}**, Category **{cat}**), the best advice for your "
            f"profile (Age: {age.capitalize()}, Condition: {cond.capitalize()}, Activity: {act.capitalize()}) is to follow the guidelines on the "
            f"dashboard. Let me know if you have specific questions about masks, exercising, opening windows, or health precautions!")
