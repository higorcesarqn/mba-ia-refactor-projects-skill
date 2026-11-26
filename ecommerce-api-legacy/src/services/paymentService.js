'use strict';

const { PAYMENT_STATUS } = require('../models/paymentModel');

// Gateway simulado: cartões iniciados por este prefixo são aprovados.
const APPROVED_CARD_PREFIX = '4';

class PaymentService {
  constructor({ gatewayKey, logger }) {
    this.gatewayKey = gatewayKey;
    this.logger = logger;
  }

  static maskCard(cardNumber) {
    return `****${String(cardNumber).slice(-4)}`;
  }

  charge({ cardNumber, amount }) {
    this.logger.info(`Processando pagamento de ${amount} com cartão ${PaymentService.maskCard(cardNumber)}`);
    return String(cardNumber).startsWith(APPROVED_CARD_PREFIX) ? PAYMENT_STATUS.PAID : PAYMENT_STATUS.DENIED;
  }
}

module.exports = { PaymentService };
