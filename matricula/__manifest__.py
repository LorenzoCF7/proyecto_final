{
    'name': 'Matricula',
    'version': '1.0',
    'category': 'Education',
    'summary': 'Módulo de matrícula de alumnos en sesiones',
    'depends': ['base', 'alumno', 'sesion'],
    'data': [
        'security/ir.model.access.csv',
        'views/views.xml',
    ],
    'installable': True,
    'application': False,
}
