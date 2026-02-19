from odoo import models, fields, api

class profesor(models.Model):
    _name = 'profesor.profesor'
    _description = 'Profesor'
    _rec_name = 'nombre'

    nombre = fields.Char(string='Nombre', required=True)
    titulacion = fields.Char(string='Titulación')

    # Relación Many2many con cursos
    cursos_id = fields.Many2many(
        'curso.curso',
        'profesor_curso_rel',
        'profesor_id',
        'curso_id',
        string='Cursos que imparte'
    )
    
    # La relación One2many se crea automáticamente desde sesion.sesion