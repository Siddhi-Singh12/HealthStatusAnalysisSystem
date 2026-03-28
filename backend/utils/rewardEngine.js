// ─── LEVEL CALCULATOR ─────────────────────────────────────────────────────────
function calculateLevel(points) {
  if (points >= 500) return 'Diamond';
  if (points >= 250) return 'Gold';
  if (points >= 100) return 'Silver';
  return 'Bronze';
}

// ─── MAIN REWARD FUNCTION ─────────────────────────────────────────────────────
function calculateRewards(healthData, user) {
  let pointsEarned = 0;
  const newBadges = [];
  const achievements = []; // messages jo dashboard pe dikhenge

  // ── 1. Risk Level improve hua? ───────────────────────────────────────────────
  const riskOrder = { 'High': 1, 'Medium': 2, 'Low': 3 };
  const prevRisk = user.lastRiskLevel;
  const currRisk = healthData.riskLevel;

  if (prevRisk && riskOrder[currRisk] > riskOrder[prevRisk]) {
    pointsEarned += 50;
    achievements.push(`🎉 Risk level improved from ${prevRisk} to ${currRisk}! +50 points`);

    // Special badge agar High se Low ho gaye
    if (prevRisk === 'High' && currRisk === 'Low') {
      newBadges.push('Health Hero');
      achievements.push('🏆 Badge unlocked: Health Hero!');
    }
  }

  // ── 2. Steps goal ───────────────────────────────────────────────────────────
  if (healthData.stepsPerDay >= 10000) {
    pointsEarned += 30;
    achievements.push('👟 10,000+ steps achieved! +30 points');

    if (!user.badges.includes('Step Master')) {
      newBadges.push('Step Master');
      achievements.push('🏅 Badge unlocked: Step Master!');
    }
  } else if (healthData.stepsPerDay >= 7500) {
    pointsEarned += 15;
    achievements.push('🚶 7,500+ steps! +15 points');
  }

  // ── 3. Sleep goal ────────────────────────────────────────────────────────────
  if (healthData.sleepHours >= 7 && healthData.sleepHours <= 9) {
    pointsEarned += 20;
    achievements.push('😴 Perfect sleep (7-9 hrs)! +20 points');

    if (!user.badges.includes('Sleep Champion')) {
      newBadges.push('Sleep Champion');
      achievements.push('🏅 Badge unlocked: Sleep Champion!');
    }
  }

  // ── 4. Stress goal ───────────────────────────────────────────────────────────
  if (healthData.stressLevel <= 4) {
    pointsEarned += 20;
    achievements.push('🧘 Low stress level! +20 points');

    if (!user.badges.includes('Zen Master')) {
      newBadges.push('Zen Master');
      achievements.push('🏅 Badge unlocked: Zen Master!');
    }
  }

  // ── 5. Healthy diet ──────────────────────────────────────────────────────────
  if (healthData.dietType === 'healthy') {
    pointsEarned += 20;
    achievements.push('🥗 Healthy diet maintained! +20 points');

    if (!user.badges.includes('Nutrition Star')) {
      newBadges.push('Nutrition Star');
      achievements.push('🏅 Badge unlocked: Nutrition Star!');
    }
  }

  // ── 6. No smoking ────────────────────────────────────────────────────────────
  if (!healthData.smokingStatus) {
    pointsEarned += 15;
    achievements.push('🚭 Smoke-free! +15 points');
  }

  // ── 7. Low risk achieve kiya ─────────────────────────────────────────────────
  if (currRisk === 'Low') {
    pointsEarned += 40;
    achievements.push('✅ Low risk achieved! +40 points');
  }

  // ── Total points calculate karo ───────────────────────────────────────────────
  const totalPoints = (user.points || 0) + pointsEarned;
  const newLevel    = calculateLevel(totalPoints);
  const levelUp     = newLevel !== user.level;

  if (levelUp) {
    achievements.push(`⬆️ Level Up! You are now ${newLevel}!`);
  }

  return {
    pointsEarned,
    totalPoints,
    newLevel,
    newBadges,
    achievements,
    levelUp
  };
}

module.exports = { calculateRewards, calculateLevel };