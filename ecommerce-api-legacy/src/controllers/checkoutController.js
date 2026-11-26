'use strict';

const { NotFoundError, PaymentDeclinedError, ValidationError } = require('../errors/AppError');
const { PAYMENT_STATUS } = require('../models/paymentModel');

const EMAIL_PATTERN = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
const CARD_PATTERN = /^\d+$/;

class CheckoutController {
  constructor({ db, users, courses, enrollments, payments, auditLogs, paymentService, passwordHasher, cache }) {
    Object.assign(this, { db, users, courses, enrollments, payments, auditLogs, paymentService, passwordHasher, cache });
  }

  static validate({ name, email, courseId, cardNumber }) {
    if (!name || !email || !courseId || !cardNumber) throw new ValidationError('Bad Request');
    if (!EMAIL_PATTERN.test(String(email))) throw new ValidationError('E-mail inválido');
    const parsedCourseId = Number(courseId);
    if (!Number.isInteger(parsedCourseId) || parsedCourseId <= 0) throw new ValidationError('Curso inválido');
    if (!CARD_PATTERN.test(String(cardNumber))) throw new ValidationError('Cartão inválido');
    return parsedCourseId;
  }

  /** Matricula o aluno no curso após aprovação do pagamento. Tudo ou nada (transação). */
  async checkout({ name, email, password, courseId, cardNumber }) {
    const parsedCourseId = CheckoutController.validate({ name, email, courseId, cardNumber });

    const course = await this.courses.findActiveById(parsedCourseId);
    if (!course) throw new NotFoundError('Curso não encontrado');

    const paymentStatus = this.paymentService.charge({ cardNumber, amount: course.price });
    if (paymentStatus !== PAYMENT_STATUS.PAID) throw new PaymentDeclinedError();

    const existingUser = await this.users.findByEmail(email);

    const { userId, enrollmentId } = await this.db.transaction(async () => {
      const id = existingUser
        ? existingUser.id
        : await this.users.create({
          name,
          email,
          passwordHash: this.passwordHasher.hash(password || this.passwordHasher.randomPassword()),
        });
      const newEnrollmentId = await this.enrollments.create(id, course.id);
      await this.payments.create(newEnrollmentId, course.price, paymentStatus);
      await this.auditLogs.record(`Checkout curso ${course.id} por ${id}`);
      return { userId: id, enrollmentId: newEnrollmentId };
    });

    this.cache.set(`last_checkout_${userId}`, course.title);
    return { msg: 'Sucesso', enrollment_id: enrollmentId };
  }
}

module.exports = { CheckoutController };
