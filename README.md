# Spam Detection System

A comprehensive SMS and Email spam detection system using Flask, machine learning, and IBM Granite models.

## 🚀 Features

- **Real-time Detection**: Instantly classify SMS and Email messages as spam or ham
- **Dual Model Support**: 
  - Local Machine Learning Model (Random Forest + TF-IDF)
  - IBM Granite AI Model integration
- **User Feedback System**: Improve accuracy by providing feedback on predictions
- **Detection History**: Track all previous detections with timestamps
- **Statistics Dashboard**: Visual analytics of detection patterns
- **Responsive UI**: Modern, mobile-friendly web interface
- **Database Storage**: SQLite database for persistent data storage
- **RESTful API**: Full API for integration with other systems

## 📋 Prerequisites

- Python 3.7 or higher
- pip (Python package manager)
- Git (optional)

## 🛠️ Installation

### 1. Clone the Repository
```bash
git clone https://github.com/yourusername/spam-detection.git
cd spam-detection
```

### 2. Create Virtual Environment
**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**Mac/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Set Up Environment Variables
Create a `.env` file in the root directory:
```env
SECRET_KEY=your-secret-key-change-this-in-production
DATABASE_URL=sqlite:///spam_detection.db
USE_LOCAL_MODEL=True

# Optional: IBM Granite Configuration
# IBM_API_KEY=your-ibm-api-key-here
# IBM_URL=https://us-south.ml.cloud.ibm.com
# IBM_PROJECT_ID=your-project-id-here
# IBM_MODEL_ID=your-model-id-here
```

### 5. Initialize the Database
The database will be automatically created when you first run the application.

## 🚦 Running the Application

### Option 1: Using run.py (Recommended)
```bash
python run.py
```

### Option 2: Direct execution
```bash
python app.py
```

### Option 3: Production mode
```bash
# On Windows
set FLASK_ENV=production
python app.py

# On Mac/Linux
export FLASK_ENV=production
python app.py
```

## 🌐 Access the Application

Open your web browser and navigate to:
```
http://localhost:5000
```

## 📊 System Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Web Browser   │───▶│   Flask App     │───▶│   ML Models     │
│   (Frontend)    │◀───│   (Backend)     │◀───│   (Local/IBM)   │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                │
                                ▼
                        ┌─────────────────┐
                        │   SQLite DB     │
                        │   (Storage)     │
                        └─────────────────┘
```

## 📁 Project Structure

```
spam-detection/
├── app.py                 # Main Flask application
├── run.py                # Launch script
├── config.py             # Configuration settings
├── .env                  # Environment variables (create this)
├── requirements.txt      # Python dependencies
├── README.md            # This file
├── models/              # Machine Learning models
│   ├── __init__.py
│   └── granite_model.py # Local and IBM model implementations
├── database/            # Database setup
│   ├── __init__.py
│   ├── db_setup.py     # SQLAlchemy models
│   └── schema.sql      # Database schema
├── static/              # Static assets
│   ├── css/
│   │   └── style.css   # Stylesheet
│   └── js/
│       └── script.js   # Frontend JavaScript
└── templates/           # HTML templates
    └── index.html      # Main page
```

## 🔧 Configuration Options

### Database Configuration
- **SQLite**: Default database (recommended for development)
- **PostgreSQL/MySQL**: Update `DATABASE_URL` in `.env` for production

### Model Configuration
- **Local Model**: Set `USE_LOCAL_MODEL=True` (default)
- **IBM Granite**: Set `USE_LOCAL_MODEL=False` and provide IBM credentials

### Security
- Change `SECRET_KEY` in production
- Enable HTTPS for production deployments
- Consider adding rate limiting for API endpoints

## 🔌 API Endpoints

### POST `/api/detect`
Detect spam in a message.

**Request:**
```json
{
    "text": "Your message here",
    "type": "sms"  // or "email"
}
```

**Response:**
```json
{
    "prediction": "spam",
    "confidence": 85.5,
    "message_id": 123,
    "message": "This message is classified as SPAM with 85.50% confidence"
}
```

### POST `/api/feedback`
Submit user feedback on a prediction.

**Request:**
```json
{
    "message_id": 123,
    "feedback": "incorrect",
    "corrected_label": "ham"
}
```

### GET `/api/history`
Get detection history.

**Query Parameters:**
- `page`: Page number (default: 1)
- `per_page`: Items per page (default: 10)

### GET `/api/stats`
Get system statistics.

## 🧪 Testing

### Sample Messages for Testing

**Spam Examples:**
```
WINNER!! You've been selected for a $1000 Walmart gift card! Click here to claim
URGENT: Your bank account has been compromised
Congratulations! You've won a free iPhone
Get rich quick! Earn $5000 weekly from home
Limited time offer! 50% off all products
```

**Ham (Non-Spam) Examples:**
```
Hi John, are we still meeting for lunch tomorrow at 1 PM?
Meeting rescheduled to 3 PM. Please confirm.
Reminder: Doctor's appointment tomorrow at 10 AM
Your package has been delivered. Track here
Thanks for your purchase. Your order #12345 is confirmed
```

## 📈 Model Performance

The local model uses:
- **Algorithm**: Random Forest Classifier
- **Features**: TF-IDF vectorization with 3000 features
- **Preprocessing**: Text normalization, stopword removal, stemming
- **Accuracy**: ~95% on SMS spam datasets

## 🔄 Adding IBM Granite Integration

1. **Sign up for IBM Cloud**: [cloud.ibm.com](https://cloud.ibm.com)
2. **Create Watson Machine Learning service**
3. **Deploy Granite model** or use existing model
4. **Get credentials** (API key, URL, Project ID, Model ID)
5. **Update `.env` file** with your credentials
6. **Set `USE_LOCAL_MODEL=False`**

## 🚀 Deployment

### Heroku Deployment
```bash
# Create Procfile
echo "web: gunicorn app:app" > Procfile

# Deploy
heroku create your-app-name
git push heroku main
```

### Docker Deployment
```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["python", "app.py"]
```

### Traditional Server
1. Install Python and dependencies
2. Configure web server (Nginx/Apache)
3. Set up WSGI (Gunicorn/uWSGI)
4. Configure SSL certificate
5. Set up firewall and security

## 🐛 Troubleshooting

### Common Issues

1. **Port already in use:**
```bash
# Change port in app.py or use:
python app.py --port 5001
```

2. **Database errors:**
```bash
# Delete existing database and restart
rm spam_detection.db
python app.py
```

3. **Module not found errors:**
```bash
# Reinstall dependencies
pip install --upgrade -r requirements.txt
```

4. **NLTK download issues:**
```python
import nltk
nltk.download('punkt')
nltk.download('stopwords')
```

### Logs
Check application logs in the terminal where you run the app. For production, consider implementing proper logging.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Create a Pull Request

## 📝 Future Enhancements

- [ ] Multi-language support
- [ ] Email attachment analysis
- [ ] URL reputation checking
- [ ] Image-based spam detection
- [ ] Real-time learning from feedback
- [ ] Advanced analytics dashboard
- [ ] Mobile app version
- [ ] API rate limiting
- [ ] User authentication
- [ ] Batch processing API

## 🏆 Performance Tips

1. **Caching**: Implement Redis for caching frequent predictions
2. **Database Indexing**: Add indexes for frequently queried columns
3. **Model Optimization**: Quantize model for faster inference
4. **CDN**: Use CDN for static assets
5. **Load Balancing**: Deploy multiple instances behind a load balancer

## 📚 Related Resources

- [Flask Documentation](https://flask.palletsprojects.com/)
- [Scikit-learn Documentation](https://scikit-learn.org/)
- [IBM Watson Machine Learning](https://cloud.ibm.com/apidocs/machine-learning)
- [SMS Spam Collection Dataset](https://www.kaggle.com/datasets/uciml/sms-spam-collection-dataset)
- [Enron Email Dataset](https://www.cs.cmu.edu/~./enron/)

## 🆘 Support

For issues and questions:
1. Check the [Troubleshooting](#-troubleshooting) section
2. Search existing GitHub issues
3. Create a new issue with detailed description

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- IBM for Granite models
- Scikit-learn team for ML libraries
- Flask team for the web framework
- Contributors and testers

---

**Happy Spam Detection!** 🛡️

If you find this project useful, please give it a ⭐ on GitHub!
