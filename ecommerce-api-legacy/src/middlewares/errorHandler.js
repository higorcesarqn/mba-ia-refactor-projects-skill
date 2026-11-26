'use strict';

const { AppError } = require('../errors/AppError');

function createErrorHandler(logger) {
  // eslint-disable-next-line no-unused-vars
  return function errorHandler(err, req, res, next) {
    if (err instanceof AppError) {
      return res.status(err.statusCode).json({ error: err.message });
    }
    if (err.type === 'entity.parse.failed') {
      return res.status(400).json({ error: 'JSON inválido' });
    }
    logger.error('Erro inesperado:', err);
    return res.status(500).json({ error: 'Erro interno do servidor' });
  };
}

function notFoundHandler(req, res) {
  res.status(404).json({ error: 'Rota não encontrada' });
}

module.exports = { createErrorHandler, notFoundHandler };
