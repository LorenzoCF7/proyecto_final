from odoo import models, fields, api

class curso(models.Model):
    _name = 'curso.curso'
    _description = 'Curso de idiomas'
    _rec_name = 'titulo'

    titulo = fields.Char(string='Título', required=True)
    descripcion = fields.Text(string='Descripción')
    nivel = fields.Selection([
        ('a1', 'A1 - Principiante'),
        ('a2', 'A2 - Elemental'),
        ('b1', 'B1 - Intermedio'),
        ('b2', 'B2 - Intermedio Alto'),
        ('c1', 'C1 - Avanzado'),
        ('c2', 'C2 - Maestría'),
    ], string='Nivel', required=True, default='a1')
    precio = fields.Float(string='Precio', required=True)
    
    # Las relaciones inversas se crean automáticamente


    



