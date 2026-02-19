from odoo import models, fields, api

class facturacion(models.Model):
    _name = 'facturacion.facturacion'
    _description = 'Facturación'
    _rec_name = 'concepto'

    cantidad = fields.Float(string='Cantidad', required=True)
    fecha_pago = fields.Date(string='Fecha de Pago', default=lambda self: fields.Date.today())
    concepto = fields.Text(string='Concepto', required=True)

    # Relación Many2one con alumno
    alumno_id = fields.Many2one(
        'alumno.alumno',
        string="Alumno",
        required=True,
        ondelete='cascade'
    )
    
    # Relación Many2one con matrícula (para vincular factura con inscripción)
    matricula_id = fields.Many2one(
        'matricula.matricula',
        string="Matrícula",
        ondelete='set null'
    )
    
    # Estado de pago
    estado = fields.Selection([
        ('pendiente', 'Pendiente'),
        ('pagado', 'Pagado'),
        ('vencido', 'Vencido'),
    ], string='Estado', default='pendiente', required=True)