const mongoose = require('mongoose');

const UserSchema = new mongoose.Schema({
  googleId:  { type: String },
  name:      { type: String, required: true },
  email:     { type: String, required: true, unique: true },
  password:  { type: String },
  avatar:    { type: String, default: '' },

  // Reward System
  points:     { type: Number, default: 0 },
  level:      { type: String, default: 'Bronze' },  // Bronze/Silver/Gold/Diamond
  badges:     { type: [String], default: [] },
  lastRiskLevel: { type: String, default: null },   // previous submission ka risk

}, { timestamps: true });

module.exports = mongoose.model('User', UserSchema);