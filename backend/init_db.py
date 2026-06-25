import os
import sys
from flask import Flask

# Add parent directory to path so we can import modules correctly
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.config import Config
from backend.models import db, BookingHistoryML, Customer, Booking, Order
from backend.ml_model import generate_synthetic_data, train_model

def init_database():
    print("Initializing Flask app database setup...")
    app = Flask(__name__)
    app.config.from_object(Config)
    db.init_app(app)
    
    with app.app_context():
        print(f"Connecting to database: {app.config['SQLALCHEMY_DATABASE_URI']}")
        
        # Create all tables
        try:
            db.create_all()
            print("Successfully created database tables (if they didn't exist).")
        except Exception as e:
            print(f"Error creating database tables: {e}")
            print("If you are using PostgreSQL, please ensure your database connection string is correct.")
            sys.exit(1)
            
        # Check if we need to seed the historical ML booking data
        history_count = BookingHistoryML.query.count()
        if history_count == 0:
            print("No booking history found. Seeding synthetic data for ML model training...")
            df = generate_synthetic_data(num_samples=600)
            
            # Batch insert
            history_records = []
            for _, row in df.iterrows():
                record = BookingHistoryML(
                    booking_date=row['booking_date'],
                    time_slot=row['time_slot'],
                    day_of_week=int(row['day_of_week']),
                    hour=int(row['hour']),
                    month=int(row['month']),
                    is_weekend=int(row['is_weekend']),
                    occupancy_percentage=float(row['occupancy_percentage'])
                )
                history_records.append(record)
                
            try:
                db.session.bulk_save_objects(history_records)
                db.session.commit()
                print(f"Successfully seeded {len(history_records)} historical booking slots to 'booking_history_ml'.")
            except Exception as e:
                db.session.rollback()
                print(f"Error seeding historical records: {e}")
        else:
            print(f"Booking history already seeded. Found {history_count} records.")
            
        # Train ML model for the first time
        print("Training ML seat predictor model...")
        try:
            train_model(db.engine)
            print("Initial ML model training completed successfully.")
        except Exception as e:
            print(f"Error training ML model: {e}")
            
        print("Database initialization complete! You are ready to run the server. No Cap! [Rocket]")

if __name__ == '__main__':
    init_database()

