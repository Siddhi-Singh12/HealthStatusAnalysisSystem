const express = require('express');
const MongoStore = require('connect-mongo');
const mongoose = require('mongoose');
const cors = require('cors');
const session = require('express-session');
const passport = require('passport');
const authRoutes = require('./routes/auth');
require('dotenv').config();
require('./config/passport');

const app = express();

// Middleware
app.use(cors({
  origin: ['http://localhost:5173', 'http://localhost:5174'], // ← dono add karo
  credentials: true
}));
app.use(express.json());


app.use(session({
  secret: process.env.SESSION_SECRET,
  resave: false,
  saveUninitialized: false,
  store: MongoStore.create({
    mongoUrl: process.env.MONGO_URI
  }),
  cookie: {
    secure: false,
    httpOnly: true,
    sameSite: 'lax'
  }
}));
// Passport
app.use(passport.initialize());
app.use(passport.session());

app.use('/api/auth', authRoutes);
// Session



// Routes
app.use('/auth', require('./routes/auth'));
app.use('/api/health', require('./routes/health'));

// DB + Server
mongoose.connect(process.env.MONGO_URI)
  .then(() => {
    console.log('✅ MongoDB connected');
    const PORT = 5001;
    app.listen(PORT, () => console.log(`🚀 Server running on http://localhost:${PORT}`));
  })
  .catch(err => console.error('MongoDB error:', err));