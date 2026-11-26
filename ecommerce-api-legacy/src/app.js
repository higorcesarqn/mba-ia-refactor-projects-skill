'use strict';

const express = require('express');
const { Database } = require('./database/connection');
const { initSchema, seed } = require('./database/schema');
const { createModels } = require('./models');
const { CheckoutController } = require('./controllers/checkoutController');
const { ReportController } = require('./controllers/reportController');
const { UserController } = require('./controllers/userController');
const { PaymentService } = require('./services/paymentService');
const { CacheService } = require('./services/cacheService');
const { passwordHasher } = require('./services/passwordHasher');
const { createLogger } = require('./services/logger');
const { createRequireAdmin } = require('./middlewares/requireAdmin');
const { createErrorHandler, notFoundHandler } = require('./middlewares/errorHandler');
const { buildRoutes } = require('./routes');

/** Composition root: cria dependências uma vez e as injeta nas camadas. */
async function createApp(config) {
  const logger = createLogger(config.logLevel);

  const db = await Database.open(config.dbPath);
  await initSchema(db);
  await seed(db, {
    passwordHasher,
    seedUserPassword: process.env.SEED_USER_PASSWORD || passwordHasher.randomPassword(),
  });

  if (!config.paymentGatewayKey) logger.warn('PAYMENT_GATEWAY_KEY não definida; usando gateway simulado');
  if (!config.adminToken) logger.warn('ADMIN_TOKEN não definido; rotas administrativas responderão 403');

  const models = createModels(db);
  const paymentService = new PaymentService({ gatewayKey: config.paymentGatewayKey, logger });
  const cache = new CacheService({ logger });

  const deps = {
    checkoutController: new CheckoutController({ db, ...models, paymentService, passwordHasher, cache }),
    reportController: new ReportController(models),
    userController: new UserController({ db, ...models }),
    requireAdmin: createRequireAdmin(config.adminToken),
  };

  const app = express();
  app.use(express.json());
  app.use('/api', buildRoutes(deps));
  app.use(notFoundHandler);
  app.use(createErrorHandler(logger));

  return { app, db, logger };
}

module.exports = { createApp };
