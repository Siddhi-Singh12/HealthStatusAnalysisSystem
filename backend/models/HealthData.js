const mongoose = require('mongoose');

const HealthDataSchema = new mongoose.Schema({
  userId:        { type: mongoose.Schema.Types.ObjectId, ref: 'User', required: true },
  age:           { type: Number, required: true },
  weight:        { type: Number },          // in kg
  height:        { type: Number },          // in cm
  sleepHours:    { type: Number, required: true },
  stepsPerDay:   { type: Number, required: true },
  stressLevel:   { type: Number, required: true }, // 1–10
  dietType:      { type: String },          // 'healthy', 'moderate', 'unhealthy'
  smokingStatus: { type: Boolean, default: false },
  alcoholUse:    { type: Boolean, default: false },

  // Calculated by backend
  riskScore:     { type: Number },
  riskLevel:     { type: String },          // 'Low', 'Medium', 'High'
  alerts:        { type: [String] },
  recommendations: { type: [String] }

}, { timestamps: true });

module.exports = mongoose.model('HealthData', HealthDataSchema);