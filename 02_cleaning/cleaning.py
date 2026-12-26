# Importando libreria
import pandas as pd
from pathlib import Path

# Cargando dataset
base = Path(__file__).parent.parent
ruta = base / "01_raw_data" / "Balaji Fast Food Sales.csv"
df_ventas = pd.read_csv(ruta)


# Investigar los datos
print(df_ventas.shape)
print(df_ventas.head())
print(df_ventas.tail())

"""
1. En "date" estan mescladoz DD-MM-YYYY y M/D/YYYY en la misma columna.
2. transaction_type tiene un montón de vacíos,  No sabemos si pagaron en Cash u Online.
3. item_type está mal escrito, dice Fastfood todo pegado, pero Beverages sí está bien, debería ser Fast Food con espacio.
4. received_by no dice quién solo dice Mr. y Mrs. Eso no es un nombre, es solo el título.
"""

# Verificando tipos, valores faltantes, duplicados
print(df_ventas.dtypes)
print(df_ventas.isnull().sum())
print(df_ventas.duplicated().sum())
"""
Se encotro date como str
En transaction_type hay 107 nulos
"""


#Contar espacios imnecesarios
columnas_texto = ['item_name', 'item_type', 'transaction_type', 'received_by', 'time_of_sale']

for col in columnas_texto:
    serie = df_ventas[col].dropna()  # quitamos los NaN primero
    con_espacios = (serie != serie.str.strip()).sum()
    print(col, "con espacios:", con_espacios)
 #Se revisaron espacios innecesarios, no se encontraron


#Limpiando fechas, primero investigar el patrón, después convertir, después comprobar que no se rompió nada.
# Separando las fechas con guion
con_guion = df_ventas[df_ventas['date'].str.contains('-', na=False)]['date']
print(con_guion.head(20))

# Ver si el primer número pasa de 12 alguna vez
primer_numero = con_guion.str.split('-').str[0].astype(int)
segundo_numero = con_guion.str.split('-').str[1].astype(int)
print("Primer numero maximo:", primer_numero.max())
print("Segundo numero maximo:", segundo_numero.max())
#el primer número nunca pase de 12 significa que el primer número es el mes.

# Despues de haber corregido el orden en date, cambiamos el tipo a datetime ya que estaba como texto 
df_ventas['date'] = pd.to_datetime(
    df_ventas['date'],
    format='mixed',
    dayfirst=False
)

print(df_ventas['date'].dtype)
print(df_ventas['date'].isnull().sum())
print(df_ventas['date'].min(), "a", df_ventas['date'].max())
print(df_ventas['date'].head(10))


# Aqui quise ver la cantidad de textos mal escritos, de como estaban antes y como quedaran despues
columnas_texto = ['item_name', 'item_type', 'transaction_type', 'received_by', 'time_of_sale']

# 4.1 Ver como viene ANTES
for col in columnas_texto:
    print("\n---", col, "ANTES ---")
    print(df_ventas[col].value_counts(dropna=False))

for col in columnas_texto:
    df_ventas[col] = df_ventas[col].str.strip().str.title()

df_ventas['item_type'] = df_ventas['item_type'].replace({
    'Fastfood': 'Fast Food'
})

print(df_ventas['item_name'].value_counts())
print(df_ventas['item_type'].value_counts())
print(df_ventas['received_by'].value_counts())    

"""
Se limpiaron los datos, texto mal escrito, 
Se corrigio el tipo de date en datetime
No se encontro duplicados
"""

# Rellenar nulos 
# Antes
print("Nulos antes:", df_ventas['transaction_type'].isnull().sum())

df_ventas['transaction_type'] = df_ventas['transaction_type'].fillna('Unknown')

# Ahora con 'Unknown'
print("Nulos despues:", df_ventas['transaction_type'].isnull().sum())
print(df_ventas['transaction_type'].value_counts(dropna=False))
print(df_ventas.isnull().sum())
print(df_ventas.head())
# Se procedio a rellenar los nulos, seria de mala desición eliminarlos ya que son ventas reales


# Aqui decidí convertir las columnas texto a category, ya que son valores repetitivos
for col in columnas_texto:
    df_ventas[col] = df_ventas[col].astype('category')

print(df_ventas.memory_usage(deep=True))
print(df_ventas.dtypes)

from pandas.api.types import CategoricalDtype

orden_dia = CategoricalDtype(
    categories=['Morning', 'Afternoon', 'Evening', 'Night', 'Midnight'],
    ordered=True
)
df_ventas['time_of_sale'] = df_ventas['time_of_sale'].astype(orden_dia)

# Se convierte a category porque son valores cerrados y repetitivos, no texto libre.
# Esto optimiza memoria y permite validar que no se cuelen valores invalidos.


# --- VALIDACION DE REGLA DE NEGOCIO ---
# transaction_amount debe ser igual a item_price * quantity

df_ventas['monto_calculado'] = df_ventas['item_price'] * df_ventas['quantity']

# No comparamos con == directo por los decimales, usamos una tolerancia de 0.01
"""
Por qué no usar ==
Porque en plata los decimales dan problemas: 0.1 * 3 en Python no es exactamente 0.3. Por eso revisamos si la diferencia es mayor a 1 centavo
"""
df_ventas['diferencia'] = (df_ventas['transaction_amount'] - df_ventas['monto_calculado']).abs()

errores = df_ventas[df_ventas['diferencia'] > 0.01]

print(f"Total filas: {len(df_ventas)}")
print(f"Filas correctas: {len(df_ventas) - len(errores)}")
print(f"Filas con error: {len(errores)}")

if len(errores) > 0:
    print(errores[['item_name', 'item_price', 'quantity', 'transaction_amount', 'monto_calculado', 'diferencia']].head(10))
else:
    print("Todas las filas cumplen la regla.")
"""
Validacion de regla de negocio: transaction_amount = item_price * quantity
Resultado: 1000/1000 filas correctas, 0 errores.
"""


# Borro las columnas temporales que use al valdar, quedando con las originales 
df_ventas = df_ventas.drop(columns=['monto_calculado', 'diferencia'])
print(df_ventas.shape)


# Reviso outliers
# Ahora revisamos los números raros, no para borrarlos, primero para entenderlos:
print(df_ventas[['item_price', 'quantity', 'transaction_amount']].describe())

print("\n--- quantity ---")
print(df_ventas['quantity'].value_counts().sort_index())

print("\n--- item_price por producto ---")
print(df_ventas.groupby('item_name', observed=True)['item_price'].agg(['min', 'max', 'nunique']))

"""
Validacion de precios: cada item_name presenta un unico item_price
en las 1000 filas. No se detectan cambios de precio en el periodo.
"""


print(df_ventas[['item_price', 'quantity', 'transaction_amount']].describe())
print(df_ventas['quantity'].value_counts().sort_index())
"""
Revision de outliers: quantity entre 1 y 15, transaction_amount 
entre 20 y 900, sin valores en cero ni negativos. Los valores 
maximos corresponden a combinaciones validas de precio x cantidad, 
por lo que no se eliminan registros.
"""


"""
order_id: 1000 unicos, 0 duplicados, rango 1 a 1000, 0 nulos.
Cada fila representa una orden distinta.
"""

print("Unicos:", df_ventas['order_id'].nunique())
print("Duplicados:", df_ventas['order_id'].duplicated().sum())
print("Minimo:", df_ventas['order_id'].min())
print("Maximo:", df_ventas['order_id'].max())
print("Nulos:", df_ventas['order_id'].isnull().sum())



 #  Guardar el dataset limpio
df_ventas.to_csv('02_cleaning/ventas_limpias.csv', index=False)
print("Archivo guardado:", df_ventas.shape)
