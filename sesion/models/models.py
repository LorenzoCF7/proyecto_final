from datetime import timedelta
from odoo import models, fields, api
from odoo.exceptions import ValidationError

class sesion(models.Model):
    _name = 'sesion.sesion'
    _description = 'Sesión de curso'
    _rec_name = 'nombre'
    
    nombre = fields.Char(string='Nombre', compute='_compute_nombre', store=True)
    color = fields.Integer(string='Color', default=0)
    
    # Campos básicos
    fecha_inicio = fields.Datetime(string='Fecha de Inicio', required=True)
    fecha_fin = fields.Datetime(string='Fecha de Fin', compute='_compute_fecha_fin', store=True)
    duracion = fields.Float(string='Duración (horas)', required=True, default=1.0)
    num_asientos = fields.Integer(string='Número de Asientos', required=True, default=20)

    # Relación Many2one con curso
    curso_id = fields.Many2one(
        'curso.curso',
        string="Curso",
        required=True
    )

    # Relación Many2one con clase
    clase_id = fields.Many2one(
        'clase.clase',
        string="Clase/Grupo",
        ondelete='cascade'
    )

    # Relación Many2one con profesor
    profesor_id = fields.Many2one(
        'profesor.profesor',
        string="Profesor",
        required=True
    )

    @api.depends('fecha_inicio', 'duracion')
    def _compute_fecha_fin(self):
        for record in self:
            if record.fecha_inicio and record.duracion:
                record.fecha_fin = record.fecha_inicio + timedelta(hours=record.duracion)
            else:
                record.fecha_fin = record.fecha_inicio

    # Nombre computado para identificar la sesión
    @api.depends('curso_id', 'fecha_inicio', 'profesor_id')
    def _compute_nombre(self):
        for record in self:
            if record.curso_id and record.fecha_inicio:
                fecha = fields.Datetime.to_string(record.fecha_inicio)[:10]
                record.nombre = f"{record.curso_id.titulo} - {fecha}"
            else:
                record.nombre = "Nueva Sesión"

    # Campo computado: Alumnos inscritos (desde matrículas confirmadas/pagadas)
    def _compute_alumnos_inscritos(self):
        for record in self:
            # Buscar matrículas confirmadas o pagadas
            if record.id:
                matriculas = self.env['matricula.matricula'].search([
                    ('sesion_id', '=', record.id),
                    ('state', 'in', ('confirmada', 'pagada'))
                ])
                record.alumnos_inscritos = matriculas.mapped('alumno_id')
            else:
                record.alumnos_inscritos = False

    alumnos_inscritos = fields.Many2many(
        'alumno.alumno',
        compute='_compute_alumnos_inscritos',
        string='Alumnos Inscritos'
    )

    # Campos computados para % de ocupación
    def _compute_ocupacion_percentage(self):
        for record in self:
            # Contar matrículas confirmadas o pagadas
            num_alumnos_matriculados = 0
            if record.id:
                num_alumnos_matriculados = self.env['matricula.matricula'].search_count([
                    ('sesion_id', '=', record.id),
                    ('state', 'in', ('confirmada', 'pagada'))
                ])
            
            num_alumnos_clase = 0
            if record.clase_id and record.clase_id.alumnos_id:
                num_alumnos_clase = len(record.clase_id.alumnos_id)
            
            num_alumnos = num_alumnos_matriculados + num_alumnos_clase
            
            if record.num_asientos > 0:
                record.ocupacion_percentage = (num_alumnos / record.num_asientos) * 100
            else:
                record.ocupacion_percentage = 0

    ocupacion_percentage = fields.Float(
        string='% Ocupación',
        compute='_compute_ocupacion_percentage'
    )

    @api.onchange('clase_id', 'num_asientos')
    def _onchange_clase_asientos(self):
        """Recalcular ocupación cuando cambia la clase o asientos"""
        self._compute_ocupacion_percentage()

    # Validación: No permitir que un profesor dé dos sesiones a la misma hora
    @api.constrains('profesor_id', 'fecha_inicio', 'duracion')
    def _check_profesor_no_duplicado(self):
        """No permitir que un profesor dé dos sesiones a la misma hora"""
        for record in self:
            if not record.profesor_id or not record.fecha_inicio or not record.duracion:
                continue
            
            fecha_fin = record.fecha_inicio + timedelta(hours=record.duracion)
            
            conflictos = self.search([
                ('profesor_id', '=', record.profesor_id.id),
                ('fecha_inicio', '<', fecha_fin),
                ('id', '!=', record.id),
            ])
            
            for sesion_conflicto in conflictos:
                fecha_fin_conflicto = sesion_conflicto.fecha_inicio + timedelta(hours=sesion_conflicto.duracion)
                
                if record.fecha_inicio < fecha_fin_conflicto:
                    raise ValidationError(
                        f"El profesor {record.profesor_id.nombre} ya tiene una sesión asignada "
                        f"en ese horario. Conflicto con '{sesion_conflicto.nombre}'."
                    )

    @api.constrains('num_asientos', 'clase_id')
    def _check_num_asientos(self):
        """Validar que el número de asientos sea positivo y que no se supere la capacidad"""
        for record in self:
            if record.num_asientos <= 0:
                raise ValidationError("El número de asientos debe ser mayor a 0.")
            
            # Calcular ocupación real
            num_alumnos_matriculados = 0
            if record.id:
                num_alumnos_matriculados = self.env['matricula.matricula'].search_count([
                    ('sesion_id', '=', record.id),
                    ('state', 'in', ('confirmada', 'pagada'))
                ])
            
            num_alumnos_clase = 0
            if record.clase_id and record.clase_id.alumnos_id:
                num_alumnos_clase = len(record.clase_id.alumnos_id)
            
            total_alumnos = num_alumnos_matriculados + num_alumnos_clase
            
            if total_alumnos > record.num_asientos:
                ocupacion = (total_alumnos / record.num_asientos) * 100
                raise ValidationError(
                    f"No hay asientos suficientes en la sesión '{record.nombre}'. "
                    f"Ocupación: {ocupacion:.1f}% ({total_alumnos}/{record.num_asientos} asientos)."
                )
    
    @api.constrains('duracion')
    def _check_duracion(self):
        """Validar que la duración sea positiva"""
        for record in self:
            if record.duracion <= 0:
                raise ValidationError("La duración debe ser mayor a 0 horas.")
