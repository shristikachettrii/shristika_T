# TourAI - AI-Powered Tour Package Provider 🌍

A comprehensive tour package provider website with AI/ML recommendation engine, Flowise chatbot integration, and advanced booking system.

## ✨ Features

### 🤖 AI/ML Powered Recommendations
- **Hybrid Recommendation Engine**: Combines collaborative filtering, content-based filtering, and popularity-based algorithms
- **User Preference Learning**: Learns from user behavior, bookings, and favorites
- **Smart Filtering**: Intelligent filtering based on budget, duration, difficulty, and preferences
- **Confidence Scoring**: Provides confidence scores for recommendations

### 💬 Flowise Chatbot Integration
- **Intelligent Chat Assistant**: AI-powered chatbot for tour recommendations and customer support
- **Natural Language Processing**: Understands user queries and provides relevant responses
- **Context Awareness**: Maintains conversation context across sessions
- **Intent Recognition**: Detects user intents (booking, recommendations, information, support)

### 🔐 User Authentication & Profiles
- **JWT-based Authentication**: Secure user authentication with token-based sessions
- **User Preferences**: Customizable user preferences for personalized recommendations
- **Booking History**: Track user's booking history and favorite packages
- **Profile Management**: Complete user profile management system

### 📅 Advanced Booking System
- **Complete Booking Flow**: From package selection to payment confirmation
- **Group Size Validation**: Automatic validation of group size constraints
- **Dynamic Pricing**: Automatic price calculation with group discounts
- **Booking Modifications**: Modify bookings with automatic fee calculation
- **Cancellation Policy**: Smart cancellation with refund calculations

### 🎨 Modern Frontend Interface
- **Responsive Design**: Mobile-first, responsive design using Bootstrap 5
- **Interactive UI**: Dynamic package cards, filters, and search functionality
- **Real-time Chat**: Integrated chat interface with the AI assistant
- **Smooth UX**: Loading states, animations, and user feedback

## 🏗️ Architecture

```
TourAI/
├── main.py                    # FastAPI application entry point
├── models.py                  # Pydantic data models
├── recommendation_engine.py   # AI/ML recommendation system
├── tour_routes.py            # Tour package API endpoints
├── auth_routes.py            # Authentication endpoints
├── booking_routes.py         # Booking system endpoints
├── flowise_integration.py    # Flowise chatbot integration
├── templates/
│   └── index.html           # Frontend template
├── static/
│   └── app.js              # Frontend JavaScript
└── requirements.txt         # Python dependencies
```

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- pip package manager

### Installation

1. **Clone or navigate to the project directory**
```bash
cd AIMLassignment
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Run the application**
```bash
py -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

4. **Access the application**
- **Website**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **Alternative API Docs**: http://localhost:8000/redoc

## 📊 API Endpoints

### Tour Packages
- `GET /tour/packages` - Get tour packages with filters
- `GET /tour/packages/{id}` - Get specific package details
- `POST /tour/recommendations` - Get AI recommendations
- `GET /tour/search` - Search packages

### Authentication
- `POST /auth/register` - Register new user
- `POST /auth/login` - User login
- `GET /auth/profile` - Get user profile
- `PUT /auth/preferences` - Update user preferences

### Bookings
- `POST /booking/bookings` - Create new booking
- `GET /booking/bookings` - Get user bookings
- `POST /booking/bookings/{id}/payment` - Process payment
- `PUT /booking/bookings/{id}/cancel` - Cancel booking

### Chat
- `POST /chat` - Chat with AI assistant

## 🧪 Testing the Application

### Demo Data
The application includes sample tour packages and a demo user account:

**Demo User Credentials:**
- Email: `demo@tourprovider.com`
- Password: `demo123`

### Sample Tour Packages
1. **Himalayan Adventure Trek** - 14-day challenging trek in Nepal ($2,499.99)
2. **Bali Cultural Immersion** - 7-day cultural experience in Indonesia ($1,299.99)
3. **Maldives Luxury Escape** - 5-day luxury beach vacation ($4,999.99)
4. **African Safari Adventure** - 10-day wildlife safari in Kenya ($3,799.99)
5. **European City Highlights** - 12-day city tour across Europe ($2,899.99)

### Testing Workflow
1. **Browse Packages**: Visit the homepage to see available tour packages
2. **Use Filters**: Try different filters (category, budget, duration, difficulty)
3. **Search**: Use the search functionality to find specific packages
4. **AI Recommendations**: Click "Get AI Recommendations" for personalized suggestions
5. **Chat Assistant**: Use the chat interface to ask about tours
6. **Authentication**: Register a new account or login with demo credentials
7. **Booking**: Try booking a package (requires login)

## 🤖 AI/ML Features

### Recommendation Engine
The recommendation system uses three approaches:

1. **Content-Based Filtering** (40% weight)
   - Matches user preferences with package features
   - Considers category, budget, duration, difficulty
   - Uses TF-IDF for text similarity

2. **Collaborative Filtering** (40% weight)
   - Finds similar users based on booking history
   - Recommends packages liked by similar users
   - Uses cosine similarity for user matching

3. **Popularity-Based** (20% weight)
   - Recommends trending and highly-rated packages
   - Balances rating and review count

### Chat Assistant
The Flowise-integrated chatbot provides:
- **Intent Recognition**: Detects user goals (booking, info, recommendations)
- **Entity Extraction**: Identifies destinations, budgets, durations from natural language
- **Context Management**: Maintains conversation state
- **Smart Responses**: Generates appropriate responses with suggestions

## 🔧 Configuration

### Environment Variables
Create a `.env` file for configuration:

```env
# API Configuration
API_HOST=0.0.0.0
API_PORT=8000

# Security
SECRET_KEY=your-secret-key-here
JWT_ALGORITHM=HS256
JWT_EXPIRE_MINUTES=30

# Flowise Integration
FLOWISE_URL=http://localhost:3000
FLOWISE_API_KEY=your-flowise-api-key

# Database (for production)
DATABASE_URL=postgresql://user:password@localhost:5432/touraid
```

### Flowise Setup
1. Install and run Flowise locally or use a hosted instance
2. Create a chatflow for tour recommendations
3. Update the `FLOWISE_URL` and `FLOWISE_API_KEY` in your environment
4. Replace `your-chatflow-id` in `flowise_integration.py` with your actual chatflow ID

## 📈 Performance Features

- **Lazy Loading**: Packages loaded on demand
- **Caching**: Recommendation results cached for performance
- **Debounced Search**: Search queries debounced to reduce API calls
- **Responsive Design**: Optimized for all device sizes
- **Error Handling**: Comprehensive error handling and user feedback

## 🛡️ Security Features

- **JWT Authentication**: Secure token-based authentication
- **Password Hashing**: Bcrypt password hashing
- **Input Validation**: Pydantic model validation
- **CORS Protection**: Configurable CORS middleware
- **Rate Limiting**: Built-in protection against abuse

## 🚀 Production Deployment

### Using Docker
```bash
# Build and run with Docker
docker-compose up --build
```

### Manual Deployment
```bash
# Install production dependencies
pip install gunicorn

# Run with Gunicorn
gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker -b 0.0.0.0:8000
```

## 📚 API Documentation

Once the application is running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new features
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License.

## 🆘 Support

For support and questions:
- Check the API documentation at `/docs`
- Review the code comments and docstrings
- Test with the provided demo data

## 🔮 Future Enhancements

- **Database Integration**: Replace in-memory storage with PostgreSQL/MongoDB
- **Payment Gateway**: Integrate with Stripe/PayPal for real payments
- **Email Notifications**: Booking confirmations and reminders
- **Advanced Analytics**: User behavior tracking and analytics
- **Mobile App**: React Native or Flutter mobile application
- **Multi-language Support**: Internationalization and localization
- **Social Features**: Reviews, ratings, and social sharing
- **Real-time Updates**: WebSocket integration for real-time features

---

🌟 **TourAI** - Making travel planning intelligent and effortless!