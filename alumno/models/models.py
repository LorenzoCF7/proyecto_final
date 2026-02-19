from odoo import models, fields, api

class alumno(models.Model):
    _name = 'alumno.alumno'
    _description = 'Alumno'
    _rec_name = "nombre"
    
    nombre = fields.Char(string='Nombre', required=True)
    apellidos = fields.Char(string='Apellidos', required=True)
    email = fields.Char(string='Email', required=True)
    
    # Las relaciones One2many se crean automáticamente desde el lado Many2one
    # Las relaciones Many2many se definen desde el módulo 'clase'

