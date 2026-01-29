
# Calculadora de Ecuaciones Diferenciales (Flask + SymPy)

## Instalación
```bash
pip install -r requirements.txt
python app.py
```

Abre: http://127.0.0.1:5000

## Cómo escribir funciones
- Potencias: `x^2`, `y^3`
- Exponencial: `exp(x)`
- Logaritmo natural: `ln(x)` o `log(x)`
- Trigonometría: `sin(x)`, `cos(x)`, `tan(x)`

## Métodos
### Separación
Escribe solo RHS en: dy/dx = RHS
Ej: `(x^2+1)/y`, `exp(x)*sin(y)`, `x*(y+1)`

### Exactas
Escribe M y N en: M dx + N dy = 0
Ej: M=`2*x*y`, N=`x^2+3*y^2`
