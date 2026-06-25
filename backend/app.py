import os
import sys
import json
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from flask_apscheduler import APScheduler
from datetime import datetime, timedelta

# Add parent directory to path so we can import modules correctly
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.config import Config
from backend.models import db, Customer, Booking, Order, Conversation, BookingHistoryML
from backend.chatbot import get_chatbot_response, DRINK_MENU
from backend.ml_model import predict_occupancy, train_model

# Initialize Flask app
app = Flask(__name__, static_folder='../frontend', static_url_path='')
CORS(app) # Enable CORS for all routes (important for Vercel -> Render cross-origin requests)
app.config.from_object(Config)

# Initialize database
db.init_app(app)

# Initialize Scheduler
scheduler = APScheduler()
scheduler.init_app(app)
scheduler.start()

# Define Capacity
CAFE_SEAT_CAPACITY = 50

# -------------------------------------------------------------
# WEEKLY ML RETRAINING SCHEDULER JOB
# -------------------------------------------------------------
@scheduler.task('cron', id='weekly_ml_retrain', day_of_week='sun', hour=23, minute=59)
def weekly_retraining_job():
    """Automatically retrains the ML model every Sunday night.
    Merges real booking logs from the 'bookings' table to improve accuracy.
    """
    with app.app_context():
        print("Scheduled Task: Commencing weekly auto-retraining...")
        try:
            # Fetch all real bookings
            real_bookings = Booking.query.all()
            
            # If there are real bookings, calculate their occupancy and push to ML history
            new_history_entries = []
            for b in real_bookings:
                # Group bookings by date and time slot to calculate total guests in that slot
                # For simplicity in this MVP, we will add each booking as a data point
                dt = datetime.strptime(b.booking_date, '%Y-%m-%d')
                time_slot_hour = int(b.time_slot.split(':')[0])
                day_of_week = dt.weekday()
                month = dt.month
                is_weekend = 1 if day_of_week in [4, 5, 6] else 0
                
                # Assume capacity occupied by this booking's guests
                occ_pct = (b.guests / CAFE_SEAT_CAPACITY) * 100.0
                
                # Check if this record is already accounted for (to prevent duplicates)
                exists = BookingHistoryML.query.filter_by(
                    booking_date=b.booking_date,
                    time_slot=b.time_slot
                ).first()
                
                if not exists:
                    new_entry = BookingHistoryML(
                        booking_date=b.booking_date,
                        time_slot=b.time_slot,
                        day_of_week=day_of_week,
                        hour=time_slot_hour,
                        month=month,
                        is_weekend=is_weekend,
                        occupancy_percentage=min(100.0, occ_pct)
                    )
                    new_history_entries.append(new_entry)
            
            if new_history_entries:
                db.session.bulk_save_objects(new_history_entries)
                db.session.commit()
                print(f"Added {len(new_history_entries)} real booking logs to ML training dataset.")
                
            # Retrain model
            train_model(db.engine)
            print("Weekly auto-retraining completed successfully.")
        except Exception as e:
            print(f"Error during weekly auto-retraining: {e}")

# -------------------------------------------------------------
# STATIC ROUTING (For local testing)
# -------------------------------------------------------------
@app.route('/')
def serve_index():
    return app.send_static_file('index.html')

@app.route('/dashboard')
def serve_dashboard():
    return app.send_static_file('dashboard.html')

# -------------------------------------------------------------
# CUSTOMER API ENDPOINTS
# -------------------------------------------------------------
@app.route('/api/menu', methods=['GET'])
def get_menu():
    """Returns the GenZ drink menu."""
    return jsonify(DRINK_MENU)

@app.route('/api/book', methods=['POST'])
def create_booking():
    """Handles new table/slot bookings."""
    data = request.json
    name = data.get('name')
    email = data.get('email')
    phone = data.get('phone')
    booking_date = data.get('booking_date')  # YYYY-MM-DD
    time_slot = data.get('time_slot')        # HH:MM
    guests = int(data.get('guests', 2))
    
    if not all([name, email, phone, booking_date, time_slot]):
        return jsonify({"error": "Missing required fields"}), 400
        
    try:
        # 1. Find or create customer
        customer = Customer.query.filter_by(phone=phone).first()
        if not customer:
            customer = Customer(name=name, email=email, phone=phone)
            db.session.add(customer)
            db.session.flush() # Populate customer.id
            
        # 2. Check current total bookings for this slot to prevent overbooking
        slot_bookings = Booking.query.filter_by(booking_date=booking_date, time_slot=time_slot).all()
        total_booked_guests = sum([b.guests for b in slot_bookings])
        
        if total_booked_guests + guests > CAFE_SEAT_CAPACITY:
            return jsonify({
                "error": "Cafe is fully booked for this slot! Try another slot, bestie. 🙅‍♀️"
            }), 400
            
        # 3. Create booking
        booking = Booking(
            customer_id=customer.id,
            booking_date=booking_date,
            time_slot=time_slot,
            guests=guests
        )
        db.session.add(booking)
        db.session.commit()
        
        return jsonify({
            "message": "Booking confirmed! See you soon, vibe check is ready! ✨",
            "booking_id": booking.id
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": f"Database error: {str(e)}"}), 500

@app.route('/api/order', methods=['POST'])
def place_order():
    """Handles drink ordering/checkout."""
    data = request.json
    name = data.get('name')
    email = data.get('email')
    phone = data.get('phone')
    items = data.get('items') # List of items in cart
    total_amount = float(data.get('total_amount', 0))
    
    if not all([name, email, phone, items]):
        return jsonify({"error": "Missing required fields"}), 400
        
    try:
        # Find or create customer
        customer = Customer.query.filter_by(phone=phone).first()
        if not customer:
            customer = Customer(name=name, email=email, phone=phone)
            db.session.add(customer)
            db.session.flush()
            
        # Create order
        order = Order(
            customer_id=customer.id,
            items=json.dumps(items),
            total_amount=total_amount
        )
        db.session.add(order)
        db.session.commit()
        
        return jsonify({
            "message": "Order placed successfully! Preparing your aesthetic drinks... 🍵⚡",
            "order_id": order.id
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": f"Database error: {str(e)}"}), 500

@app.route('/api/chatbot', methods=['POST'])
def chatbot_interaction():
    """Processes chat messages and logs conversational history."""
    data = request.json
    user_message = data.get('message')
    session_id = data.get('session_id', 'anonymous_session')
    
    if not user_message:
        return jsonify({"error": "Message is empty"}), 400
        
    try:
        # Save user message to database
        user_log = Conversation(session_id=session_id, sender='user', message=user_message)
        db.session.add(user_log)
        
        # Get historical conversations for context (last 6 messages)
        history = Conversation.query.filter_by(session_id=session_id).order_by(Conversation.created_at.asc()).all()
        history_data = [{"sender": h.sender, "message": h.message} for h in history]
        
        # Call Gemini model (or fallback)
        ai_reply, suggested_drinks = get_chatbot_response(user_message, history_data)
        
        # Save AI reply to database
        bot_log = Conversation(session_id=session_id, sender='bot', message=ai_reply)
        db.session.add(bot_log)
        db.session.commit()
        
        return jsonify({
            "reply": ai_reply,
            "suggested_drinks": suggested_drinks
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": f"Chatbot execution error: {str(e)}"}), 500

# -------------------------------------------------------------
# OWNER / DASHBOARD API ENDPOINTS
# -------------------------------------------------------------
@app.route('/api/predict', methods=['GET'])
def get_prediction():
    """Predicts occupancy percentage for a date and time slot."""
    date_str = request.args.get('date') # YYYY-MM-DD
    time_slot = request.args.get('time_slot') # HH:MM
    
    if not date_str or not time_slot:
        # Default to next Friday night at 8 PM if inputs are missing
        today = datetime.now()
        days_ahead = 4 - today.weekday() # Friday is 4
        if days_ahead <= 0: # Already past Friday
            days_ahead += 7
        next_friday = today + timedelta(days=days_ahead)
        date_str = next_friday.strftime('%Y-%m-%d')
        time_slot = "20:00"
        
    try:
        predicted_pct = predict_occupancy(date_str, time_slot, db.engine)
        
        # Provide helper preparation recommendations based on predicted percentage
        preparation_advice = "Normal operational staffing. Standard inventory levels. ☕"
        if predicted_pct >= 85:
            preparation_advice = "CRITICAL: 90%+ Booking Expected! Schedule extra staff, double milk/boba inventory, and prep serving tables in advance! 🚨🔥"
        elif predicted_pct >= 65:
            preparation_advice = "MODERATE: High occupancy likely. Schedule an extra barista and increase boba prep. 🥤✨"
            
        return jsonify({
            "date": date_str,
            "time_slot": time_slot,
            "predicted_occupancy_percentage": predicted_pct,
            "capacity_seats": CAFE_SEAT_CAPACITY,
            "estimated_seats_booked": round((predicted_pct / 100.0) * CAFE_SEAT_CAPACITY, 1),
            "advice": preparation_advice
        })
    except Exception as e:
        return jsonify({"error": f"Prediction model error: {str(e)}"}), 500

@app.route('/api/retrain', methods=['POST', 'GET'])
def trigger_retraining():
    """Manually triggers ML model retraining on updated database tables."""
    try:
        # Merge real booking logs into ML dataset
        real_bookings = Booking.query.all()
        new_history_entries = 0
        
        for b in real_bookings:
            dt = datetime.strptime(b.booking_date, '%Y-%m-%d')
            time_slot_hour = int(b.time_slot.split(':')[0])
            day_of_week = dt.weekday()
            month = dt.month
            is_weekend = 1 if day_of_week in [4, 5, 6] else 0
            occ_pct = (b.guests / CAFE_SEAT_CAPACITY) * 100.0
            
            exists = BookingHistoryML.query.filter_by(
                booking_date=b.booking_date,
                time_slot=b.time_slot
            ).first()
            
            if not exists:
                new_entry = BookingHistoryML(
                    booking_date=b.booking_date,
                    time_slot=b.time_slot,
                    day_of_week=day_of_week,
                    hour=time_slot_hour,
                    month=month,
                    is_weekend=is_weekend,
                    occupancy_percentage=min(100.0, occ_pct)
                )
                db.session.add(new_entry)
                new_history_entries += 1
                
        if new_history_entries > 0:
            db.session.commit()
            
        # Re-run training
        train_model(db.engine)
        
        # Count total records in training set
        total_training_records = BookingHistoryML.query.count()
        
        return jsonify({
            "status": "Success",
            "message": f"ML Model retrained successfully! Integrated {new_history_entries} new booking logs.",
            "total_records_used": total_training_records
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": f"Manual retraining failed: {str(e)}"}), 500

@app.route('/api/dashboard/stats', methods=['GET'])
def get_dashboard_stats():
    """Retrieves full cafe dashboard statistics."""
    try:
        total_customers = Customer.query.count()
        total_bookings = Booking.query.count()
        total_orders = Order.query.count()
        
        orders = Order.query.all()
        total_revenue = sum([o.total_amount for o in orders])
        
        # Recent bookings (limit 10)
        recent_bookings = []
        bookings = Booking.query.order_by(Booking.created_at.desc()).limit(10).all()
        for b in bookings:
            cust = Customer.query.get(b.customer_id)
            recent_bookings.append({
                "id": b.id,
                "customer_name": cust.name if cust else "Anonymous",
                "phone": cust.phone if cust else "N/A",
                "booking_date": b.booking_date,
                "time_slot": b.time_slot,
                "guests": b.guests,
                "status": b.status,
                "created_at": b.created_at.strftime('%Y-%m-%d %H:%M')
            })
            
        # Recent orders (limit 10)
        recent_orders = []
        orders_recent = Order.query.order_by(Order.created_at.desc()).limit(10).all()
        for o in orders_recent:
            cust = Customer.query.get(o.customer_id)
            try:
                items_list = json.loads(o.items)
            except Exception:
                items_list = []
            recent_orders.append({
                "id": o.id,
                "customer_name": cust.name if cust else "Anonymous",
                "items": items_list,
                "total_amount": o.total_amount,
                "status": o.status,
                "created_at": o.created_at.strftime('%Y-%m-%d %H:%M')
            })
            
        # Live conversations logs (limit 15 exchanges)
        chat_logs = []
        chats = Conversation.query.order_by(Conversation.created_at.desc()).limit(30).all()
        for c in reversed(chats): # Return in chronological order
            chat_logs.append({
                "session_id": c.session_id,
                "sender": c.sender,
                "message": c.message,
                "created_at": c.created_at.strftime('%H:%M:%S')
            })
            
        # Aggregate Popular Drinks count
        drink_counts = {}
        for o in Order.query.all():
            try:
                items_list = json.loads(o.items)
                for item in items_list:
                    name = item.get('name')
                    qty = int(item.get('quantity', 1))
                    drink_counts[name] = drink_counts.get(name, 0) + qty
            except Exception:
                pass
                
        popular_drinks = [{"name": k, "sales": v} for k, v in drink_counts.items()]
        popular_drinks.sort(key=lambda x: x['sales'], reverse=True)
        
        # Calculate booking count per day of week (for graphs)
        day_stats = [0] * 7 # Mon-Sun
        for b in Booking.query.all():
            try:
                dt = datetime.strptime(b.booking_date, '%Y-%m-%d')
                day_stats[dt.weekday()] += 1
            except Exception:
                pass
                
        return jsonify({
            "total_customers": total_customers,
            "total_bookings": total_bookings,
            "total_orders": total_orders,
            "total_revenue": round(total_revenue, 2),
            "recent_bookings": recent_bookings,
            "recent_orders": recent_orders,
            "chat_logs": chat_logs,
            "popular_drinks": popular_drinks,
            "bookings_by_day": day_stats
        })
    except Exception as e:
        return jsonify({"error": f"Failed to fetch stats: {str(e)}"}), 500

# Run local web server
if __name__ == '__main__':
    port = Config.PORT
    print(f"No Cap Cafe backend server launching on port {port}...")
    app.run(host='0.0.0.0', port=port, debug=True)
