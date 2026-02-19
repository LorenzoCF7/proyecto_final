from odoo import models, fields, api

class clase(models.Model):
    _name = 'clase.clase'
    _description = 'Clase o Grupo'
    _rec_name = 'nombre'

    nombre = fields.Char(string='Nombre del Grupo', required=True)
    horario = fields.Text(string='Horario')
    
    # Relación Many2many con alumnos
    alumnos_id = fields.Many2many(
        'alumno.alumno',
        'alumno_clase_rel',
        'clase_id',
        'alumno_id',
        string='Alumnos'
    )
    
    # La relación One2many se crea automáticamente desde sesion.sesion

    