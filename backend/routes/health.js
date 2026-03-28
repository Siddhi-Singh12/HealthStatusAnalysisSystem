const express = require('express');
const router = express.Router();
const HealthData = require('../models/HealthData');
const isAuth = require('../middleware/isAuth');
const { calculateRewards } = require('../utils/rewardEngine');
const User = require('../models/User');
// ─── RISK PREDICTION ENGINE ──────────────────────────────────────────────────
function predictRisk(data) {
  let score = 0;
  const alerts = [];
  const recommendations = [];

  // Sleep check
  if (data.sleepHours < 6) {
    score += 2;
    alerts.push('⚠️ Low sleep detected (less than 6 hours)');
    recommendations.push('Aim for 7–9 hours of sleep each night.');
  } else if (data.sleepHours >= 9) {
    score += 1;
    alerts.push('ℹ️ Oversleeping may indicate health issues.');
    recommendations.push('Try to maintain a consistent sleep schedule.');
  }

  // Steps / Activity check
  if (data.stepsPerDay < 5000) {
    score += 2;
    alerts.push('⚠️ Very low physical activity (under 5,000 steps)');
    recommendations.push('Walk at least 7,000–10,000 steps daily.');
  } else if (data.stepsPerDay < 7500) {
    score += 1;
    alerts.push('ℹ️ Moderate activity — try to increase your daily steps.');
  }

  // Stress check
  if (data.stressLevel >= 8) {
    score += 2;
    alerts.push('⚠️ High stress level detected');
    recommendations.push('Practice mindfulness, meditation, or yoga to reduce stress.');
  } else if (data.stressLevel >= 5) {
    score += 1;
    recommendations.push('Try short breaks and breathing exercises during the day.');
  }

  // Diet check
  if (data.dietType === 'unhealthy') {
    score += 2;
    alerts.push('⚠️ Poor diet habits detected');
    recommendations.push('Reduce processed food intake. Add more vegetables and fruits.');
  } else if (data.dietType === 'moderate') {
    score += 1;
    recommendations.push('Improve your diet with more whole grains and lean protein.');
  }

  // Smoking
  if (data.smokingStatus) {
    score += 3;
    alerts.push('🚨 Smoking significantly increases disease risk');
    recommendations.push('Seek support to quit smoking immediately.');
  }

  // Alcohol
  if (data.alcoholUse) {
    score += 1;
    alerts.push('ℹ️ Alcohol use can elevate health risks.');
    recommendations.push('Limit alcohol to occasional and moderate use.');
  }

  // BMI check (if height and weight provided)
  if (data.weight && data.height) {
    const heightM = data.height / 100;
    const bmi = data.weight / (heightM * heightM);
    if (bmi >= 30) {
      score += 2;
      alerts.push(`⚠️ BMI is ${bmi.toFixed(1)} — classified as Obese`);
      recommendations.push('Work with a nutritionist to create a healthy weight loss plan.');
    } else if (bmi >= 25) {
      score += 1;
      alerts.push(`ℹ️ BMI is ${bmi.toFixed(1)} — classified as Overweight`);
      recommendations.push('Incorporate cardio exercises 3–4 times per week.');
    }
  }

  // Age factor
  if (data.age > 45) score += 1;
  if (data.age > 60) score += 1;

  // Determine risk level
  let riskLevel;
  if (score <= 3)       riskLevel = 'Low';
  else if (score <= 7)  riskLevel = 'Medium';
  else                  riskLevel = 'High';

  return { riskScore: score, riskLevel, alerts, recommendations };
}

// ─── ROUTES ───────────────────────────────────────────────────────────────────

// POST /api/health/submit — Submit health form
router.post('/submit', isAuth, async (req, res) => {
  try {
    const { riskScore, riskLevel, alerts, recommendations } = predictRisk(req.body);

    const healthEntry = await HealthData.create({
      userId: req.user._id,
      ...req.body,
      riskScore,
      riskLevel,
      alerts,
      recommendations
    });
    const rewards = calculateRewards(healthEntry, req.user);

    // User ke points, level, badges update karo
    const allBadges = [...new Set([...req.user.badges, ...rewards.newBadges])];

    await User.findByIdAndUpdate(req.user._id, {
      points:        rewards.totalPoints,
      level:         rewards.newLevel,
      badges:        allBadges,
      lastRiskLevel: riskResult.riskLevel   // next time compare karne ke liye
    });

    // Response mein rewards bhi bhejo
    res.json({
      success: true,
      data:    healthEntry,
      rewards: {
        pointsEarned:  rewards.pointsEarned,
        totalPoints:   rewards.totalPoints,
        level:         rewards.newLevel,
        levelUp:       rewards.levelUp,
        newBadges:     rewards.newBadges,
        achievements:  rewards.achievements
      }
    });

  } catch (err) {
    console.error(err);
    res.status(500).json({ message: 'Server error' });
  }
    
});

// GET /api/health/latest — Get most recent entry for dashboard
router.get('/latest', isAuth, async (req, res) => {
  try {
    const latest = await HealthData.findOne({ userId: req.user._id })
                                   .sort({ createdAt: -1 });
    res.json({ data: latest });
  } catch (err) {
    res.status(500).json({ message: 'Server error' });
  }
});

// GET /api/health/history — Get all past entries
router.get('/history', isAuth, async (req, res) => {
  try {
    const history = await HealthData.find({ userId: req.user._id })
                                    .sort({ createdAt: -1 });
    res.json({ data: history });
  } catch (err) {
    res.status(500).json({ message: 'Server error' });
  }
});

module.exports = router;