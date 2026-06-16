import os
import joblib
from main import app, PredictRequest, ChatRequest, ProfileSchema
import advisor

def test_model_files():
    assert os.path.exists("aqi_model.joblib"), "Model file does not exist!"
    assert os.path.exists("model_metadata.joblib"), "Model metadata file does not exist!"
    print("[OK] Model files validation passed.")

def test_aqi_breakdown():
    # Good range: 10 ug/m3 should be Good (AQI <= 50)
    details = advisor.calculate_aqi_details(10.0)
    assert details["category"] == "Good"
    assert 0 <= details["aqi"] <= 50
    
    # Hazardous range: 400 ug/m3 should be Hazardous
    details = advisor.calculate_aqi_details(400.0)
    assert details["category"] == "Hazardous"
    print("[OK] AQI breakpoints mapping passed.")

def test_advisor_logic():
    # Test sensitive age group with asthma
    advice = advisor.generate_health_advice(120.0, "child", "asthma", "sports")
    assert "asthma" in advice["health_insight"].lower()
    # Check that recommendation relates to avoiding/reducing activity
    assert len(advice["activity_guideline"]) > 0
    print("[OK] Health Advisor logic passed.")

def test_predict_endpoint():
    # Create a dummy request
    req = PredictRequest(
        temperature=25.0,
        humidity=60.0,
        wind_speed=10.0,
        traffic_density=100.0,
        industrial_proximity=2.0,
        solar_radiation=500.0,
        age_group="adult",
        condition="none",
        activity="commute"
    )
    from main import predict_aqi
    res = predict_aqi(req)
    assert "pm25" in res
    assert "aqi" in res
    assert "advice" in res
    assert res["pm25"] > 0
    print(f"[OK] Predict API mock call passed. Predicted PM2.5: {res['pm25']} (AQI: {res['aqi']})")

def test_chat_endpoint():
    # Create chat request
    req = ChatRequest(
        message="Should I wear a mask?",
        pm25=120.0,
        profile=ProfileSchema(
            age_group="child",
            condition="asthma",
            activity="sports"
        )
    )
    from main import chat_with_advisor
    res = chat_with_advisor(req)
    assert "response" in res
    assert "mask" in res["response"].lower() or "respirator" in res["response"].lower()
    print(f"[OK] Chat API mock call passed. Bot response: '{res['response'][:60]}...'")

if __name__ == "__main__":
    print("Running BreathSafe Automated Tests...")
    test_model_files()
    test_aqi_breakdown()
    test_advisor_logic()
    test_predict_endpoint()
    test_chat_endpoint()
    print("All tests passed successfully!")
