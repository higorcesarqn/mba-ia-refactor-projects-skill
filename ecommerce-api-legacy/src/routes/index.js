'use strict';

const express = require('express');
const { checkoutRoutes } = require('./checkoutRoutes');
const { adminRoutes } = require('./adminRoutes');
const { userRoutes } = require('./userRoutes');

function buildRoutes(deps) {
  const router = express.Router();
  router.use(checkoutRoutes(deps));
  router.use(adminRoutes(deps));
  router.use(userRoutes(deps));
  return router;
}

module.exports = { buildRoutes };
