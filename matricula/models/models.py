from datetime import timedelta
from odoo import models, fields, api
from odoo.exceptions import ValidationError


class matricula(models.Model):
    _name = 'matricula.matricula'
    _description = 'Matricula de alumno en sesión'
    _rec_name = 'nombre'
    
    nombre = fields.Char(string='Nombre', compute='_compute_nombre', store=True)

    # Relación Many2one con alumno
    alumno_id = fields.Many2one(
        'alumno.alumno',
        string="Alumno",
        required=True,
        ondelete='cascade'
    )

    # Relación Many2one con sesión
    sesion_id = fields.Many2one(
        'sesion.sesion',
        string="Sesión",
        required=True,
        ondelete='cascade'
    )

    # Campo de estado: Flujo de estados de matrícula
    state = fields.Selection(
        selection=[
            ('borrador', 'En Borrador'),
            ('confirmada', 'Confirmada'),
            ('pagada', 'Pagada'),
        ],
        default='borrador',
        string='Estado de Matrícula',
        required=True
    )

    fecha_inscripcion = fields.Date(
        default=lambda self: fields.Date.today(),
        string='Fecha de Inscripción'
    )

    # Nombre computado para identificar la matrícula
    @api.depends('alumno_id', 'sesion_id')
    def _compute_nombre(self):
        for record in self:
            if record.alumno_id and record.sesion_id:
                record.nombre = f"{record.alumno_id.nombre} - {record.sesion_id.nombre}"
            else:
                record.nombre = "Nueva Matrícula"

    # Campo computado para mostrar información de la sesión
    @api.depends('sesion_id')
    def _compute_sesion_info(self):
        for record in self:
            record.sesion_fecha = record.sesion_id.fecha_inicio
            record.sesion_profesor = record.sesion_id.profesor_id.id if record.sesion_id.profesor_id else False

    sesion_fecha = fields.Datetime(
        string='Fecha de Sesión',
        compute='_compute_sesion_info',
        store=True
    )

    sesion_profesor = fields.Many2one(
        'profesor.profesor',
        string='Profesor',
        compute='_compute_sesion_info',
        store=True
    )

    # Métodos de acción para cambiar estado
    def action_confirmar(self):
        """Cambiar estado de Borrador a Confirmada"""
        for record in self:
            if record.state == 'borrador':
                record.state = 'confirmada'
                # Forzar recalculo de sesión
                if record.sesion_id:
                    record.sesion_id._compute_ocupacion_percentage()
        return True

    def action_pagar(self):
        """Cambiar estado de Confirmada a Pagada y crear factura"""
        for record in self:
            if record.state == 'confirmada':
                record.state = 'pagada'
                # Forzar recalculo de sesión
                if record.sesion_id:
                    record.sesion_id._compute_ocupacion_percentage()
                # Crear factura automática al marcar como pagada
                facturas_existentes = self.env['facturacion.facturacion'].search([
                    ('matricula_id', '=', record.id)
                ])
                if not facturas_existentes:
                    self.env['facturacion.facturacion'].create({
                        'alumno_id': record.alumno_id.id,
                        'matricula_id': record.id,
                        'cantidad': record.sesion_id.curso_id.precio if record.sesion_id.curso_id else 0.0,
                        'concepto': f'Pago de matrícula - {record.sesion_id.nombre}',
                        'fecha_pago': fields.Date.today(),
                        'estado': 'pagado',
                    })
        return True

    def action_borrador(self):
        """Volver a estado Borrador"""
        for record in self:
            if record.state in ('confirmada', 'pagada'):
                record.state = 'borrador'
                # Forzar recalculo de sesión
                if record.sesion_id:
                    record.sesion_id._compute_ocupacion_percentage()
        return True

    @api.model_create_multi
    def create(self, vals_list):
        """Override create para recalcular ocupación de sesión"""
        records = super(matricula, self).create(vals_list)
        # Recalcular para todas las sesiones afectadas
        sesiones = records.mapped('sesion_id')
        for sesion in sesiones:
            sesion._compute_ocupacion_percentage()
        return records

    def unlink(self):
        """Override unlink para recalcular ocupación de sesión"""
        sesiones = self.mapped('sesion_id')
        result = super(matricula, self).unlink()
        # Recalcular después de eliminar
        for sesion in sesiones:
            if sesion.exists():
                sesion._compute_ocupacion_percentage()
        return result

    # Validaciones
    @api.constrains('alumno_id', 'sesion_id')
    def _check_matricula_unica(self):
        """No permitir que un alumno se matricule dos veces en la misma sesión"""
        for record in self:
            duplicado = self.search([
                ('alumno_id', '=', record.alumno_id.id),
                ('sesion_id', '=', record.sesion_id.id),
                ('id', '!=', record.id),
            ])
            if duplicado:
                raise ValidationError(
                    f"El alumno {record.alumno_id.nombre} ya está matriculado en esta sesión."
                )

    _sql_constraints = [
        (
            'matricula_unique_alumno_sesion',
            'UNIQUE(alumno_id, sesion_id)',
            'El alumno ya está matriculado en esta sesión'
        ),
    ]
