# JWT Authentication Project

## Overview

This project demonstrates a complete implementation of JSON Web Token (JWT) authentication in a web application. JWT authentication is a stateless authentication mechanism that allows secure communication between client and server by using signed tokens. This implementation includes user registration, login, token generation, validation, and protected routes.

## Technologies Used

- **Backend**: Flask
- **Database**: PostgreSQL, SQLite
- **Authentication**: JSON Web Tokens (JWT)
- **Password Hashing**: werkzeug.security
- **Validation**: Flask-WTF 
- **Environment Management**: python-dotenv
- **Frontend**: React.js (if applicable)
- **HTTP Client**: Axios for API calls

## Installation

1. **Clone the repository**:
   ```bash
   git clone https://github.com/yourusername/jwt-authentication.git
   cd jwt-authentication
   ```

2. **Install dependencies**:
   ```bash
   pipenv install
   ```

3. **Set up environment variables**:
   Create a `.env` file in the root directory with the following variables:
   ```
   FLASK_APP=app.py
   FLASK_ENV=development
   DATABASE_URI=sqlite:///jwt_auth.db
   JWT_SECRET=your_super_secret_jwt_key_here
   JWT_EXPIRE=3600
   ```

4. **Initialize the database** (if running locally):
   ```bash
   pipenv run flask db init
   pipenv run flask db migrate -m "Initial migration"
   pipenv run flask db upgrade
   ```

5. **Run the application**:
   ```bash
   pipenv run flask run
   ```

## Project Structure

```
jwt-authentication/
├── models/
│   └── User.py          # User model with SQLAlchemy
├── routes/
│   ├── auth.py          # Authentication routes (register, login)
│   └── protected.py     # Protected routes requiring authentication
├── middleware/
│   └── auth.py          # JWT authentication decorator
├── config/
│   └── database.py      # Database connection configuration
├── utils/
│   └── jwt.py           # JWT utility functions
├── app.py               # Main Flask application
├── requirements.txt     # Python dependencies
└── .env                 # Environment variables
```

## JWT Authentication Logic

### 1. User Registration

**Endpoint**: `POST /api/auth/register`

**Process**:
1. Validate user input (email, password, name)
2. Check if user already exists
3. Hash the password using bcrypt
4. Create new user in database
5. Generate JWT token
6. Return token and user data

from flask import Blueprint, request, jsonify
from werkzeug.security import generate_password_hash
from models import User, db
import jwt
import datetime
import os

auth = Blueprint('auth', __name__)

@auth.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    name = data.get('name')
    email = data.get('email')
    password = data.get('password')

    # Check if user already exists
    existing_user = User.query.filter_by(email=email).first()
    if existing_user:
        return jsonify({'msg': 'User already exists'}), 400

    # Hash password
    hashed_password = generate_password_hash(password)

    # Create new user
    new_user = User(name=name, email=email, password=hashed_password)
    db.session.add(new_user)
    db.session.commit()

    # Generate JWT
    payload = {
        'user_id': new_user.id,
        'exp': datetime.datetime.utcnow() + datetime.timedelta(seconds=int(os.getenv('JWT_EXPIRE', 3600)))
    }
    token = jwt.encode(payload, os.getenv('JWT_SECRET', 'your_jwt_secret'), algorithm='HS256')

    return jsonify({'token': token}), 201

### 2. User Login

**Endpoint**: `POST /api/auth/login`

**Process**:
1. Validate user input
2. Find user by email
3. Compare passwords using bcrypt
4. Generate JWT token if authentication successful
5. Return token and user data

### 3. Token Validation

**Decorator**: `middleware/auth.py`

**Process**:
1. Extract token from Authorization header
2. Verify token using JWT secret
3. Decode token to get user ID
4. Attach user to Flask g object
5. Proceed to protected route

**Code Logic**:
```python
from functools import wraps
from flask import request, jsonify, g
import jwt
import os

def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None

        # Get token from Authorization header
        auth_header = request.headers.get('Authorization')
        if auth_header and auth_header.startswith('Bearer '):
            token = auth_header.replace('Bearer ', '')

        if not token:
            return jsonify({'msg': 'No token, authorization denied'}), 401

        try:
            # Verify token
            decoded = jwt.decode(token, os.getenv('JWT_SECRET', 'your_jwt_secret'), algorithms=['HS256'])
            g.user_id = decoded.get('user_id')  # attach user ID to global context
        except jwt.ExpiredSignatureError:
            return jsonify({'msg': 'Token has expired'}), 401
        except jwt.InvalidTokenError:
            return jsonify({'msg': 'Token is not valid'}), 401

        return f(*args, **kwargs)

    return decorated


### 4. Protected Routes

**Example**: `GET /api/protected/profile`

**Process**:
1. Apply authentication middleware
2. Access user data from req.user
3. Fetch user profile from database
4. Return profile data

## API Endpoints

### Authentication Routes

- `POST /api/auth/register` - Register a new user
- `POST /api/auth/login` - Login user and return JWT token

### Protected Routes

- `GET /api/protected/profile` - Get user profile (requires authentication)
- `PUT /api/protected/profile` - Update user profile (requires authentication)

## Security Considerations

1. **Password Security**: Passwords are hashed using werkzeug.security
2. **Token Expiration**: JWT tokens have configurable expiration time
3. **HTTPS**: Always use HTTPS in production to encrypt token transmission
4. **Secret Key**: Keep JWT secret key secure and rotate periodically
5. **Input Validation**: All inputs are validated using Flask-WTF or marshmallow
6. **Rate Limiting**: Implement rate limiting to prevent brute force attacks
7. **CORS**: Configure CORS properly for cross-origin requests

## Usage Example

### Frontend Integration

```javascript
// Login function
const login = async (email, password) => {
  const response = await axios.post('/api/auth/login', { email, password });
  const token = response.data.token;

  // Store token in localStorage
  localStorage.setItem('token', token);

  // Set token in headers for future requests
  axios.defaults.headers.common['Authorization'] = `Bearer ${token}`;
};

// Making authenticated requests
const getProfile = async () => {
  const response = await axios.get('/api/protected/profile');
  console.log(response.data);
};
```

## Testing

Run tests using:
```bash
pipenv run pytest
```

## Deployment

1. Set up production database (postgreSQL, sqllite recommended)
2. Configure environment variables for production
3. Build and deploy to hosting service (AWS)
4. Ensure HTTPS is enabled

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## License

This project is licensed under the MIT License.
