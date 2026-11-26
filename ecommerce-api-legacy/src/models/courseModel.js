'use strict';

class CourseModel {
  constructor(db) { this.db = db; }

  findActiveById(id) {
    return this.db.get('SELECT id, title, price FROM courses WHERE id = ? AND active = 1', [id]);
  }

  /** Cursos com matrículas, alunos e pagamentos em uma única query (sem N+1). */
  findFinancialRows() {
    return this.db.all(`
      SELECT c.id      AS course_id,
             c.title   AS course_title,
             e.id      AS enrollment_id,
             u.name    AS student_name,
             p.amount  AS payment_amount,
             p.status  AS payment_status
        FROM courses c
        LEFT JOIN enrollments e ON e.course_id = c.id
        LEFT JOIN users u       ON u.id = e.user_id
        LEFT JOIN payments p    ON p.enrollment_id = e.id
       ORDER BY c.id, e.id`);
  }
}

module.exports = { CourseModel };
