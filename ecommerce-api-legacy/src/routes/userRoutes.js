'use strict';

const express = require('express');
const { asyncHandler } = require('../middlewares/asyncHandler');

function userRoutes({ userController, requireAdmin }) {
  const router = express.Router();

  router.delete('/users/:id', requireAdmin, asyncHandler(async (req, res) => {
    res.status(200).json(await userController.deleteUser(req.params.id));
  }));

  return router;
}

module.exports = { userRoutes };
