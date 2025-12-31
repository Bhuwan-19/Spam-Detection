from flask import Flask, render_template, request, jsonify
from config import Config
from database.db_setup import db, Message, Feedback
from models.granite_model import LocalSpamDetector, IBMGraniteModel
import json
from datetime import datetime

app = Flask(__name__)
app.config.from_object(Config)

# Initialize database
db.init_app(app)

# Initialize models
local_model = LocalSpamDetector()
ibm_model = None

if not app.config['USE_LOCAL_MODEL'] and app.config['IBM_API_KEY']:
    ibm_model = IBMGraniteModel(
        api_key=app.config['IBM_API_KEY'],
        url=app.config['IBM_URL'],
        project_id=app.config['IBM_PROJECT_ID'],
        model_id=app.config['IBM_MODEL_ID']
    )

with app.app_context():
    # Create database tables
    db.create_all()
    # Train local model with default data if not trained
    if not local_model.is_trained:
        local_model.load_or_train_default()

@app.route('/')
def index():
    """Render the main page"""
    return render_template('index.html')

@app.route('/api/detect', methods=['POST'])
def detect_spam():
    """API endpoint for spam detection"""
    try:
        data = request.json
        text = data.get('text', '').strip()
        message_type = data.get('type', 'sms').lower()
        
        if not text:
            return jsonify({'error': 'No text provided'}), 400
        
        if message_type not in ['sms', 'email']:
            return jsonify({'error': 'Invalid message type'}), 400
        
        # Use IBM Granite model if available and configured, otherwise use local model
        if ibm_model and not app.config['USE_LOCAL_MODEL']:
            prediction, confidence = ibm_model.predict(text)
        else:
            prediction, confidence = local_model.predict(text)
        
        # Save to database
        message = Message(
            content=text,
            message_type=message_type,
            prediction=prediction,
            confidence=confidence
        )
        
        db.session.add(message)
        db.session.commit()
        
        response = {
            'prediction': prediction,
            'confidence': round(confidence * 100, 2),
            'message_id': message.id,
            'message': f"This message is classified as {prediction.upper()} with {confidence:.2%} confidence"
        }
        
        return jsonify(response)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/feedback', methods=['POST'])
def submit_feedback():
    """API endpoint for user feedback"""
    try:
        data = request.json
        message_id = data.get('message_id')
        feedback = data.get('feedback')
        corrected_label = data.get('corrected_label')
        
        if not message_id or not feedback:
            return jsonify({'error': 'Missing required fields'}), 400
        
        # Save feedback
        feedback_entry = Feedback(
            message_id=message_id,
            user_feedback=feedback,
            corrected_label=corrected_label
        )
        
        db.session.add(feedback_entry)
        db.session.commit()
        
        return jsonify({'success': True, 'message': 'Feedback submitted successfully'})
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/history', methods=['GET'])
def get_history():
    """Get detection history"""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        
        messages = Message.query.order_by(Message.created_at.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        history = []
        for msg in messages.items:
            history.append({
                'id': msg.id,
                'content': msg.content[:100] + '...' if len(msg.content) > 100 else msg.content,
                'type': msg.message_type,
                'prediction': msg.prediction,
                'confidence': round(msg.confidence * 100, 2),
                'timestamp': msg.created_at.strftime('%Y-%m-%d %H:%M:%S')
            })
        
        return jsonify({
            'history': history,
            'total': messages.total,
            'pages': messages.pages,
            'current_page': messages.page
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Get statistics about detections"""
    try:
        total_messages = Message.query.count()
        spam_count = Message.query.filter_by(prediction='spam').count()
        ham_count = Message.query.filter_by(prediction='ham').count()
        
        sms_count = Message.query.filter_by(message_type='sms').count()
        email_count = Message.query.filter_by(message_type='email').count()
        
        # Average confidence
        avg_confidence_result = db.session.query(db.func.avg(Message.confidence)).scalar()
        avg_confidence = round(avg_confidence_result * 100, 2) if avg_confidence_result else 0
        
        stats = {
            'total_detections': total_messages,
            'spam_count': spam_count,
            'ham_count': ham_count,
            'sms_count': sms_count,
            'email_count': email_count,
            'spam_percentage': round((spam_count / total_messages * 100), 2) if total_messages > 0 else 0,
            'avg_confidence': avg_confidence
        }
        
        return jsonify(stats)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)