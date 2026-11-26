'use strict';

const { NotFoundError, ValidationError } = require('../errors/AppError');

class UserController {
  constructor({ db, users, enrollments, payments }) {
    Object.assign(this, { db, users, enrollments, payments });
  }

  /** Remove o usuário e, na mesma transação, suas matrículas e pagamentos (sem órfãos). */
  async deleteUser(rawId) {
    const id = Number(rawId);
    if (!Number.isInteger(id) || id <= 0) throw new ValidationError('Id de usuário inválido');

    const user = await this.users.findById(id);
    if (!user) throw new NotFoundError('Usuário não encontrado');

    await this.db.transaction(async () => {
      await this.payments.deleteByUser(id);
      await this.enrollments.deleteByUser(id);
      await this.users.delete(id);
    });
    return { msg: 'Usuário deletado' };
  }
}

module.exports = { UserController };
