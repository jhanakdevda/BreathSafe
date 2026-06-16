from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
import joblib
import os
import uvicorn
import pandas as pd


import advisor

app = FastAPI(title="BreathSafe - ML Based Air Health Risk Assessment System")

# Paths and models
model_path = "aqi_model.joblib"
metadata_path = "model_metadata.joblib"
model = None
metadata = None

# Load model and metadata
if os.path.exists(model_path):
    model = joblib.load(model_path)
if os.path.exists(metadata_path):
    metadata = joblib.load(metadata_path)

class PredictRequest(BaseModel):
    temperature: float
    humidity: float
    wind_speed: float
    traffic_density: float
    industrial_proximity: float
    solar_radiation: float
    age_group: str
    condition: str
    activity: str

class ProfileSchema(BaseModel):
    age_group: str
    condition: str
    activity: str

class ChatRequest(BaseModel):
    message: str
    pm25: float
    profile: ProfileSchema

@app.get("/")
def read_root():
    return FileResponse("static/index.html")

@app.post("/api/predict")
def predict_aqi(data: PredictRequest):
    global model
    if model is None:
        # Fallback reload if it wasn't loaded
        if os.path.exists(model_path):
            model = joblib.load(model_path)
        else:
            raise HTTPException(status_code=503, detail="Machine Learning model is not available. Please run train_model.py first.")
            
    # Prepare inputs for the model in correct order and names
    features = pd.DataFrame([{
        'temperature': data.temperature,
        'humidity': data.humidity,
        'wind_speed': data.wind_speed,
        'traffic_density': data.traffic_density,
        'industrial_proximity': data.industrial_proximity,
        'solar_radiation': data.solar_radiation
    }])
    
    # Predict PM2.5 using Scikit-Learn RandomForest Model
    predicted_pm25 = float(model.predict(features)[0])
    
    # Get AQI details (Index, category description, etc.)
    aqi_details = advisor.calculate_aqi_details(predicted_pm25)
    
    # Generate custom advice
    advice = advisor.generate_health_advice(
        predicted_pm25, 
        data.age_group, 
        data.condition, 
        data.activity
    )
    
    return {
        "pm25": round(predicted_pm25, 2),
        "aqi": aqi_details["aqi"],
        "category": aqi_details["category"],
        "description": aqi_details["description"],
        "color": aqi_details["color"],
        "advice": advice
    }

@app.post("/api/chat")
def chat_with_advisor(data: ChatRequest):
    response_msg = advisor.respond_to_chat(
        data.message, 
        data.pm25, 
        data.profile.model_dump()
    )
    return {"response": response_msg}

# Mount static files directory
app.mount("/static", StaticFiles(directory="static"), name="static")

if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
