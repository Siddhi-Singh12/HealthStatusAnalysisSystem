// Protects routes — only logged-in users can access
const isAuth = (req, res, next) => {
  if (req.isAuthenticated()) {
    return next();
  }
  res.status(401).json({ message: 'Please log in first' });
};

module.exports = isAuth;