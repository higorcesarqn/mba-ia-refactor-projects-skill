'use strict';

const crypto = require('node:crypto');

const SALT_BYTES = 16;
const KEY_LENGTH = 64;

/** Hash de senha com scrypt + salt aleatório; verificação em tempo constante. */
const passwordHasher = {
  hash(password) {
    const salt = crypto.randomBytes(SALT_BYTES).toString('hex');
    const derived = crypto.scryptSync(password, salt, KEY_LENGTH).toString('hex');
    return `${salt}:${derived}`;
  },

  verify(password, stored) {
    const [salt, derived] = String(stored).split(':');
    if (!salt || !derived) return false;
    const candidate = crypto.scryptSync(password, salt, KEY_LENGTH);
    const expected = Buffer.from(derived, 'hex');
    return expected.length === candidate.length && crypto.timingSafeEqual(candidate, expected);
  },

  randomPassword() {
    return crypto.randomBytes(24).toString('base64url');
  },
};

module.exports = { passwordHasher };
