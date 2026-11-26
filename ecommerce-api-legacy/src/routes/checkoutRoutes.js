'use strict';

const express = require('express');
const { asyncHandler } = require('../middlewares/asyncHandler');

function checkoutRoutes({ checkoutController }) {
  const router = express.Router();

  router.post('/checkout', asyncHandler(async (req, res) => {
    // Contrato externo mantido (usr, eml, pwd, c_id, card); nomes internos descritivos.
    const { usr: name, eml: email, pwd: password, c_id: courseId, card: cardNumber } = req.body || {};
    const result = await checkoutController.checkout({ name, email, password, courseId, cardNumber });
    res.status(200).json(result);
  }));

  return router;
}

module.exports = { checkoutRoutes };
