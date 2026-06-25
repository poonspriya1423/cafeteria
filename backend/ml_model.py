import os
import pandas as pd
import numpy as np
from datetime import datetime
import joblib
from sklearn.ensemble import RandomForestRegressor

# Define model path
MODEL_PATH = os.path.join(os.path.dirname(__file__), 'seat_predictor.joblib')

def generate_synthetic_data(num_samples=600):
    """Generates realistic booking occupancy history for the past 90 days.
    Peak times are Friday/Saturday/Sunday nights (6 PM - 10 PM).
    """
    np.random.seed(42)
    
    # Generate dates over last 90 days
    base_date = datetime.now()
    dates = pd.date_range(end=base_date, periods=num_samples // 6 + 1, freq='D')
    
    data = []
    # Slots available: 10:00, 12:00, 14:00, 16:00, 18:00, 20:00, 22:00
    slots = [10, 12, 14, 16, 18, 20, 22]
    
    for dt in dates:
        day_of_week = dt.weekday() # 0 = Monday, 6 = Sunday
        month = dt.month
        is_weekend = 1 if day_of_week in [4, 5, 6] else 0 # Fri, Sat, Sun are peak
        
        for hour in slots:
            # Base occupancy depends on day of week and hour
            if is_weekend:
                if hour >= 18: # Evening peak weekend
                    base_occ = np.random.uniform(80, 98)
                elif hour >= 12 and hour <= 14: # Lunch peak weekend
                    base_occ = np.random.uniform(60, 80)
                else: # Other times weekend
                    base_occ = np.random.uniform(40, 65)
            else:
                if hour >= 18 and hour <= 20: # Weekday evening
                    base_occ = np.random.uniform(50, 75)
                elif hour >= 12 and hour <= 14: # Weekday lunch
                    base_occ = np.random.uniform(45, 65)
                else: # Weekday slow times
                    base_occ = np.random.uniform(15, 40)
            
            # Add random noise
            occupancy = min(100.0, max(0.0, base_occ + np.random.normal(0, 5)))
            
            data.append({
                'booking_date': dt.strftime('%Y-%m-%d'),
                'time_slot': f"{hour:02d}:00",
                'day_of_week': day_of_week,
                'hour': hour,
                'month': month,
                'is_weekend': is_weekend,
                'occupancy_percentage': round(occupancy, 2)
            })
            
    df = pd.DataFrame(data[:num_samples])
    return df

def train_model(db_engine=None):
    """Trains the Random Forest model on historical booking data.
    If db_engine is provided, it tries to read from the 'booking_history_ml' table.
    Otherwise, it generates synthetic data.
    """
    df = None
    if db_engine:
        try:
            # Try loading from MySQL/PostgreSQL
            df = pd.read_sql_table('booking_history_ml', con=db_engine)
            print(f"Successfully loaded {len(df)} records from the database for training.")
        except Exception as e:
            print(f"Could not load data from database ({e}). Generating synthetic training data instead.")
            df = generate_synthetic_data()
    else:
        df = generate_synthetic_data()
        
    # Feature engineering: ensure features exist
    if 'day_of_week' not in df.columns:
        df['datetime'] = pd.to_datetime(df['booking_date'])
        df['day_of_week'] = df['datetime'].dt.weekday
        df['month'] = df['datetime'].dt.month
        df['is_weekend'] = df['day_of_week'].apply(lambda x: 1 if x in [4, 5, 6] else 0)
        df['hour'] = df['time_slot'].apply(lambda x: int(x.split(':')[0]))
        
    # Drop rows with missing targets
    df = df.dropna(subset=['occupancy_percentage'])
    
    X = df[['day_of_week', 'hour', 'month', 'is_weekend']]
    y = df['occupancy_percentage']
    
    # Train Random Forest model
    model = RandomForestRegressor(n_estimators=100, random_state=42)
    model.fit(X, y)
    
    # Save the model
    joblib.dump(model, MODEL_PATH)
    print(f"ML Model trained successfully and saved to: {MODEL_PATH}")
    return model

def predict_occupancy(date_str, time_slot_str, db_engine=None):
    """Predicts occupancy percentage for a given date and time slot.
    date_str: 'YYYY-MM-DD'
    time_slot_str: 'HH:MM' (24-hour format)
    """
    # Load model, train if not exists
    if not os.path.exists(MODEL_PATH):
        print("Model file not found. Training model now...")
        model = train_model(db_engine)
    else:
        model = joblib.load(MODEL_PATH)
        
    try:
        dt = datetime.strptime(date_str, '%Y-%m-%d')
    except ValueError:
        # Fallback to today if date format invalid
        dt = datetime.now()
        
    try:
        hour = int(time_slot_str.split(':')[0])
    except (ValueError, IndexError):
        hour = 18 # Default to 6 PM
        
    day_of_week = dt.weekday()
    month = dt.month
    is_weekend = 1 if day_of_week in [4, 5, 6] else 0
    
    # Build feature row
    features = pd.DataFrame([{
        'day_of_week': day_of_week,
        'hour': hour,
        'month': month,
        'is_weekend': is_weekend
    }])
    
    # Predict
    predicted_val = model.predict(features)[0]
    return min(100.0, max(0.0, round(float(predicted_val), 2)))
