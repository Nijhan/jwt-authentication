# JWT Authentication Project

## Overview

This project demonstrates a complete implementation of JSON Web Token (JWT) authentication in a web application. JWT authentication is a stateless authentication mechanism that allows secure communication between client and server by using signed tokens. This implementation includes user registration, login, token generation, validation, and protected routes.

## Technologies Used

- **Backend**: Node.js with Express.js framework
- **Database**: MongoDB with Mongoose ODM
- **Authentication**: JSON Web Tokens (JWT)
- **Password Hashing**: bcryptjs
- **Validation**: Joi for input validation
- **Environment Management**: dotenv for configuration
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
   npm install
   ```

3. **Set up environment variables**:
   Create a `.env` file in the root directory with the following variables:
   ```
   PORT=5000
   MONGODB_URI=mongodb://localhost:27017/jwt-auth
   JWT_SECRET=your_super_secret_jwt_key_here
   JWT_EXPIRE=7d
   ```

4. **Start MongoDB** (if running locally):
   ```bash
   mongod
   ```

5. **Run the application**:
   ```bash
   npm start
   ```

## Project Structure

```
jwt-authentication/
├── models/
│   └── User.js          # User model with Mongoose schema
├── routes/
│   ├── auth.js          # Authentication routes (register, login)
│   └── protected.js     # Protected routes requiring authentication
├── middleware/
│   └── auth.js          # JWT authentication middleware
├── config/
│   └── database.js      # Database connection configuration
├── utils/
│   └── jwt.js           # JWT utility functions
├── app.js               # Main Express application
├── server.js            # Server startup file
└── package.json         # Dependencies and scripts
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

**Code Logic**:
```javascript
const bcrypt = require('bcryptjs');
const jwt = require('jsonwebtoken');
const User = require('../models/User');

exports.register = async (req, res) => {
  const { name, email, password } = req.body;

  // Check if user exists
  let user = await User.findOne({ email });
  if (user) {
    return res.status(400).json({ msg: 'User already exists' });
  }

  // Hash password
  const salt = await bcrypt.genSalt(10);
  const hashedPassword = await bcrypt.hash(password, salt);

  // Create user
  user = new User({
    name,
    email,
    password: hashedPassword
  });

  await user.save();

  // Generate JWT
  const payload = { user: { id: user.id } };
  jwt.sign(payload, process.env.JWT_SECRET, { expiresIn: process.env.JWT_EXPIRE }, (err, token) => {
    if (err) throw err;
    res.json({ token });
  });
};
```

### 2. User Login

**Endpoint**: `POST /api/auth/login`

**Process**:
1. Validate user input
2. Find user by email
3. Compare passwords using bcrypt
4. Generate JWT token if authentication successful
5. Return token and user data

### 3. Token Validation

**Middleware**: `middleware/auth.js`

**Process**:
1. Extract token from Authorization header
2. Verify token using JWT secret
3. Decode token to get user ID
4. Attach user to request object
5. Proceed to next middleware/route

**Code Logic**:
```javascript
const jwt = require('jsonwebtoken');

module.exports = function(req, res, next) {
  const token = req.header('Authorization').replace('Bearer ', '');

  if (!token) {
    return res.status(401).json({ msg: 'No token, authorization denied' });
  }

  try {
    const decoded = jwt.verify(token, process.env.JWT_SECRET);
    req.user = decoded.user;
    next();
  } catch (err) {
    res.status(401).json({ msg: 'Token is not valid' });
  }
};
```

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

1. **Password Security**: Passwords are hashed using bcrypt with salt rounds
2. **Token Expiration**: JWT tokens have configurable expiration time
3. **HTTPS**: Always use HTTPS in production to encrypt token transmission
4. **Secret Key**: Keep JWT secret key secure and rotate periodically
5. **Input Validation**: All inputs are validated using Joi schemas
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
npm test
```

## Deployment

1. Set up production database (MongoDB Atlas recommended)
2. Configure environment variables for production
3. Build and deploy to hosting service (Heroku, AWS, etc.)
4. Ensure HTTPS is enabled

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## License

This project is licensed under the MIT License.
