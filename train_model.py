import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, r2_score
import joblib

def generate_aqi_data(n_samples=2000, random_seed=42):
    np.random.seed(random_seed)
    
    # Generate realistic ranges for environmental factors
    temperature = np.random.uniform(-5, 42, n_samples)          # °C
    humidity = np.random.uniform(15, 95, n_samples)             # %
    wind_speed = np.random.uniform(0.5, 38, n_samples)          # km/h
    traffic_density = np.random.uniform(5, 180, n_samples)       # vehicles/min
    industrial_proximity = np.random.uniform(0.5, 18, n_samples) # km
    solar_radiation = np.random.uniform(0, 950, n_samples)      # W/m2
    
    # Calculate PM2.5 based on complex atmospheric equations
    # Base pollution
    pm25 = 12.0
    
    # Traffic increases PM2.5 (major factor)
    pm25 += traffic_density * 0.45
    
    # Industrial zone proximity (exponential decay with distance)
    pm25 += 45.0 * np.exp(-industrial_proximity / 4.0)
    
    # Wind speed disperses particulate matter (dilution effect)
    pm25 = pm25 * (1.0 - (wind_speed / 48.0))
    
    # Temperature and Solar Radiation influence photochemical reactions (smog)
    # High temp + high solar + high traffic = photochemical PM2.5 creation
    smog_effect = (temperature > 25).astype(float) * (solar_radiation / 400.0) * (traffic_density / 80.0) * 8.0
    pm25 += smog_effect
    
    # Humidity effect:
    # Under high wind (> 15 km/h), humidity has minor effect.
    # Under low wind (< 8 km/h), high humidity creates heavy smog/mist trapping PM2.5.
    # But extremely high humidity (> 85%) might trigger rain which washes away PM2.5.
    humidity_effect = np.zeros(n_samples)
    for i in range(n_samples):
        if humidity[i] > 85: # Rain wash-out
            humidity_effect[i] = -12.0
        elif humidity[i] > 70 and wind_speed[i] < 8: # Smog accumulation
            humidity_effect[i] = (humidity[i] - 70) * 0.5
        else:
            humidity_effect[i] = 0.0
    
    pm25 += humidity_effect
    
    # Add random variations/noise
    noise = np.random.normal(0, 4.0, n_samples)
    pm25 += noise
    
    # Bound PM2.5 to be physically realistic
    pm25 = np.clip(pm25, 2.0, 480.0)
    
    # Create DataFrame
    df = pd.DataFrame({
        'temperature': temperature,
        'humidity': humidity,
        'wind_speed': wind_speed,
        'traffic_density': traffic_density,
        'industrial_proximity': industrial_proximity,
        'solar_radiation': solar_radiation,
        'pm25': pm25
    })
    
    return df

def calculate_aqi(pm25):
    """
    US EPA Standard AQI calculation for PM2.5
    """
    # Breakpoints: (C_low, C_high, I_low, I_high)
    breakpoints = [
        (0.0, 12.0, 0, 50),
        (12.1, 35.4, 51, 100),
        (35.5, 55.4, 101, 150),
        (55.5, 150.4, 151, 200),
        (150.5, 250.4, 201, 300),
        (250.5, 350.4, 301, 400),
        (350.5, 500.4, 401, 500)
    ]
    
    for c_low, c_high, i_low, i_high in breakpoints:
        if c_low <= pm25 <= c_high:
            return round(((i_high - i_low) / (c_high - c_low)) * (pm25 - c_low) + i_low)
            
    if pm25 > 500.4:
        return 500
    return 0

def train_and_save_model():
    print("Generating synthetic air quality dataset...")
    df = generate_aqi_data(2500)
    
    X = df[['temperature', 'humidity', 'wind_speed', 'traffic_density', 'industrial_proximity', 'solar_radiation']]
    y = df['pm25']
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    print("Training RandomForestRegressor model...")
    model = RandomForestRegressor(n_estimators=100, max_depth=12, random_state=42)
    model.fit(X_train, y_train)
    
    # Evaluate model
    y_pred = model.predict(X_test)
    mae = mean_absolute_error(y_test, y_pred)
    r2 = r2_score(y_test, y_pred)
    
    print(f"Model Training Completed!")
    print(f"Mean Absolute Error (MAE): {mae:.3f} ug/m3")
    print(f"R2 Score: {r2:.3f}")
    
    # Save the model
    joblib.dump(model, 'aqi_model.joblib')
    print("Model saved to 'aqi_model.joblib'")
    
    # Save metadata/feature order
    metadata = {
        'features': list(X.columns),
        'mae': mae,
        'r2': r2
    }
    joblib.dump(metadata, 'model_metadata.joblib')
    print("Model metadata saved to 'model_metadata.joblib'")

if __name__ == '__main__':
    train_and_save_model()
