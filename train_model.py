import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report
import joblib

def generate_synthetic_data(n_samples=1000):
    """
    Generates synthetic traffic data for training.
    Features: 
    - hour (0-23)
    - day_of_week (0-6)
    - vehicle_count (integer)
    - avg_speed (float)
    
    Target:
    - congestion_level (0: Low, 1: Medium, 2: High)
    """
    np.random.seed(42)
    
    # Feature generation
    hours = np.random.randint(0, 24, n_samples)
    days = np.random.randint(0, 7, n_samples)
    
    # Vehicle count roughly correlated with time (peak hours 7-9am, 5-7pm)
    vehicle_counts = []
    avg_speeds = []
    congestion_levels = []
    
    for h in hours:
        # Simple logic to simulate peak hours
        if 7 <= h <= 9 or 17 <= h <= 19:
            base_count = np.random.randint(50, 100)
            base_speed = np.random.uniform(10, 30)
        elif 10 <= h <= 16:
            base_count = np.random.randint(30, 70)
            base_speed = np.random.uniform(30, 50)
        else: # Night
            base_count = np.random.randint(5, 30)
            base_speed = np.random.uniform(50, 80)
            
        vehicle_counts.append(base_count)
        avg_speeds.append(base_speed)
        
        # Determine congestion level based on speed and count
        # This is a simplification for the "ground truth"
        if base_speed < 25 or base_count > 80:
            congestion_levels.append(2) # High
        elif base_speed < 45 or base_count > 50:
            congestion_levels.append(1) # Medium
        else:
            congestion_levels.append(0) # Low

    df = pd.DataFrame({
        'hour': hours,
        'day_of_week': days,
        'vehicle_count': vehicle_counts,
        'avg_speed': avg_speeds,
        'congestion_level': congestion_levels
    })
    
    return df

def train():
    print("Generating synthetic data...")
    df = generate_synthetic_data(2000)
    
    X = df[['hour', 'day_of_week', 'vehicle_count', 'avg_speed']]
    y = df['congestion_level']
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    print("Training Random Forest Classifier...")
    clf = RandomForestClassifier(n_estimators=100, random_state=42)
    clf.fit(X_train, y_train)
    
    print("Evaluating model...")
    y_pred = clf.predict(X_test)
    print(classification_report(y_test, y_pred))
    
    print("Saving model to traffic_model.pkl...")
    joblib.dump(clf, 'traffic_model.pkl')
    print("Done.")

if __name__ == "__main__":
    train()
