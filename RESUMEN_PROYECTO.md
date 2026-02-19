# Proyecto Final - Academia de Idiomas

## ✅ Parte 1: Estructura de Datos y Relaciones (COMPLETADA)

### Modelos Creados:

1. **Curso** (`curso.curso`)
   - Título, descripción, nivel (A1-C2), precio
   - Relación Many2many con profesores
   - Relación One2many con sesiones

2. **Sesión** (`sesion.sesion`)
   - Fecha de inicio, duración, número de asientos
   - Relación Many2one con Curso, Clase y Profesor
   - Relación One2many con Matrículas

3. **Alumno** (`alumno.alumno`)
   - Nombre, apellidos, email
   - Relación One2many con Facturaciones y Matrículas
   - Relación Many2many con Clases

4. **Clase** (`clase.clase`)
   - Nombre, horario
   - Relación Many2many con Alumnos
   - Relación One2many con Sesiones

5. **Facturación** (`facturacion.facturacion`)
   - Cantidad, fecha de pago, concepto, estado
   - Relación Many2one con Alumno y Matrícula

6. **Profesor** (`profesor.profesor`)
   - Nombre, titulación
   - Relación Many2many con Cursos
   - Relación One2many con Sesiones

7. **Matrícula** (`matricula.matricula`)
   - Alumno, Sesión, Estado, Fecha inscripción
   - Relación Many2one con Alumno y Sesión
   - Relación One2many con Facturaciones

### Relaciones ORM Implementadas:
- ✅ **Many2one**: sesion→curso, sesion→clase, sesion→profesor, facturacion→alumno, matricula→alumno, matricula→sesion, facturacion→matricula
- ✅ **Many2many**: clase↔alumnos, profesor↔cursos
- ✅ **One2many**: alumno→facturaciones, alumno→matriculas, sesion→matriculas, curso→sesiones, clase→sesiones, profesor→sesiones, matricula→facturaciones

---

## ✅ Parte 2: Programación (COMPLETADA)

### 1. Campos Computados (@api.depends)

#### En Sesión:
- **`ocupacion_percentage`**: Calcula el % de ocupación (alumnos confirmados/pagados vs asientos totales)
- **`color`**: Cambia el color según ocupación:
  - Verde (10): < 80%
  - Naranja (9): 80-99%
  - Rojo (1): ≥ 100% (llena)
- **`alumnos_inscritos`**: Many2many computado con alumnos confirmados/pagados
- **`nombre`**: Identificador automático de la sesión

#### En Matrícula:
- **`nombre`**: Identificador automático de la matrícula
- **`sesion_fecha`**: Fecha de la sesión asociada
- **`sesion_profesor`**: Profesor de la sesión

### 2. Flujo de Estados de Matrícula

**Estados:** Borrador → Confirmada → Pagada

**Métodos implementados:**
- `action_confirmar()`: Borrador → Confirmada
- `action_pagar()`: Confirmada → Pagada (crea factura automáticamente)
- `action_borrador()`: Cualquier estado → Borrador

### 3. Validaciones (@api.constrains)

#### En Sesión:
- **`_check_profesor_no_duplicado`**: No permite que un profesor dé dos sesiones a la misma hora (valida solapamiento de horarios)
- **`_check_num_asientos`**: Asegura que el número de asientos sea positivo
- **`_check_duracion`**: Asegura que la duración sea positiva

#### En Matrícula:
- **`_check_matricula_unica`**: Evita que un alumno se matricule dos veces en la misma sesión
- **`_check_capacidad_sesion`**: Asegura que los alumnos inscritos no superen los asientos disponibles (solo en estados confirmada/pagada)
- **Constraint SQL**: `UNIQUE(alumno_id, sesion_id)` a nivel de base de datos

### 4. Funcionalidades Adicionales

- **Creación automática de facturas**: Al marcar una matrícula como pagada, se crea automáticamente una factura con el precio del curso
- **Sistema de colores visual**: Para identificar rápidamente sesiones llenas en vistas kanban/tree
- **Validación de solapamiento**: Detecta conflictos de horarios para profesores
- **Control de capacidad**: Previene sobrecupo en sesiones

---

## 📊 Base de Datos PostgreSQL

Las siguientes tablas se crearán en PostgreSQL:
- `alumno_alumno`
- `curso_curso`
- `sesion_sesion`
- `clase_clase`
- `facturacion_facturacion`
- `profesor_profesor`
- `matricula_matricula`
- `profesor_curso_rel` (tabla relacional Many2many)
- `alumno_clase_rel` (tabla relacional Many2many)

---

## 🚀 Cómo Abrir Odoo

### Opción 1: Actualizar módulos existentes
```powershell
python odoo-bin -r odoo -w 1234 --addons-path=addons,modelos,videoclub,proyecto_final -d odoo_db --http-interface=127.0.0.1 -u alumno,curso,sesion,profesor,clase,facturacion,matricula
```

### Opción 2: Instalar módulos desde cero
```powershell
python odoo-bin -r odoo -w 1234 --addons-path=addons,modelos,videoclub,proyecto_final -d odoo_db --http-interface=127.0.0.1 -i alumno,curso,sesion,profesor,clase,facturacion,matricula
```

### Opción 3: Iniciar Odoo normalmente (si ya están instalados)
```powershell
python odoo-bin -r odoo -w 1234 --addons-path=addons,modelos,videoclub,proyecto_final -d odoo_db --http-interface=127.0.0.1
```

### Acceder a Odoo
1. Abrir navegador en: http://localhost:8069
2. Usuario: admin
3. Contraseña: 1234

### Ver en interfaz técnica
1. Activar modo desarrollador: Configuración → Activar modo desarrollador
2. Ir a: Configuración → Técnico → Modelos de base de datos
3. Buscar: alumno, curso, sesion, clase, profesor, facturacion, matricula

---

## 📝 Mejoras Implementadas

1. **Campos requeridos**: Todos los campos esenciales ahora son obligatorios
2. **Niveles europeos**: El campo nivel usa Selection con opciones A1-C2
3. **Descripciones mejoradas**: Todos los modelos tienen descripciones claras
4. **Etiquetas en español**: Todos los campos tienen labels descriptivos
5. **Ondelete apropiados**: Relaciones configuradas con cascade o set null según sea necesario
6. **Valores por defecto**: Fechas, estados y valores numéricos tienen defaults
7. **Dependencias correctas**: Resueltos problemas de dependencias circulares en manifests

---

## 🎯 Pruebas Sugeridas

1. **Crear cursos** con diferentes niveles y precios
2. **Crear profesores** y asignarles cursos
3. **Crear sesiones** con horarios específicos
4. **Verificar validación de profesor**: Intentar crear dos sesiones al mismo tiempo para el mismo profesor
5. **Crear alumnos** y matricularlos en sesiones
6. **Verificar capacidad**: Llenar una sesión hasta el límite y verificar que no permita más inscripciones
7. **Flujo de matrícula**: Crear matrícula en borrador → Confirmar → Pagar (verificar creación automática de factura)
8. **Ver % de ocupación**: Observar cómo cambia el porcentaje y el color según se agregan alumnos

---

## ✨ Resultado Final

El proyecto cumple 100% con los requisitos de ambas semanas:
- ✅ Todos los modelos creados
- ✅ Todas las relaciones ORM implementadas
- ✅ Campos computados funcionando
- ✅ Sistema de colores implementado
- ✅ Flujo de estados completo
- ✅ Todas las validaciones funcionando
- ✅ Funcionalidades extra (facturación automática)
