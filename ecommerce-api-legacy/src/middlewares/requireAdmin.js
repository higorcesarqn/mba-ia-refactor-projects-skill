'use strict';

const crypto = require('node:crypto');
const { ForbiddenError } = require('../errors/AppError');

/** Exige o header X-Admin-Token igual a ADMIN_TOKEN. Sem token configurado, nega sempre. */
function createRequireAdmin(adminToken) {
  const expected = Buffer.from(adminToken || '');
  return function requireAdmin(req, res, next) {
    const provided = Buffer.from(req.get('X-Admin-Token') || '');
    const valid = expected.length > 0
      && provided.length === expected.length
      && crypto.timingSafeEqual(provided, expected);
    return valid ? next() : next(new ForbiddenError());
  };
}

module.exports = { createRequireAdmin };
