import streamlit as st #es la libreria principal es la encargada de crear la app
import pandas as pd #libreria para manejar dataframes/dataframe es la estructura de datos principal
import matplotlib.pyplot as plt #libreria para graficos
import numpy as np #libreria para calculos numericos

# Configuración de la página
st.set_page_config(page_title="Reporte de Ventas", layout="wide")
# es el titulo principal de la app
st.title("Datos de Ventas y Reporte Financiero")

# barra lateral para subir archivo
st.sidebar.header("Cargar archivo de datos")
# variable que sirve para subir archivos
uploaded_file = st.sidebar.file_uploader("Subir archivo CSV", type=["csv"])

# es la condicion que verifica si se subio un archivo evita errores
if uploaded_file is not None:
    # Cargar datos// es una variable de datos que guarda el dataframe
    df = pd.read_csv(uploaded_file)
    
    # Crear una columna de fecha para ordenar los gráficos correctamente/ el formato 
    #string permite que se ordene alfabeticamente / datatime convierte a formato fecha
    df['Fecha'] = pd.to_datetime(df['Año'].astype(str) + '-' + df['Mes'].astype(str) + '-01')
    df = df.sort_values('Fecha')

    # Filtro de Sucursal es una variable lista que contiene todas las sucursales únicas en el DataFrame
    st.sidebar.subheader("Filtros")
    sucursales = ["Todas"] + list(df['Sucursal'].unique())
    #variable del tipo string que guarda texto
    sucursal_seleccionada = st.sidebar.selectbox("Seleccionar Sucursal", sucursales)

    # Filtrar el DataFrame según la selección// aplicar filtro
    if sucursal_seleccionada != "Todas":
        datos = df[df['Sucursal'] == sucursal_seleccionada]
        st.header(f"Datos de Sucursal: {sucursal_seleccionada}")
    else:
        datos = df
        st.header("Datos de Todas las Sucursales")

    # --- CUERPO PRINCIPAL ---
    
    # Obtener lista de productos únicos en los datos filtrados/ variable datos
    productos = datos['Producto'].unique()

    #variable de iteracion que recorre cada producto en la lista de productos
    # para cada producto crea un contenedor con su respectiva informacion
    for producto in productos:
        with st.container(border=True): # contenedor visual para cada producto
            st.subheader(f"Producto: {producto}")
            
            # Filtrar datos solo de este producto
            datos_prod = datos[datos['Producto'] == producto]
            
            # calculos
            # Precio promedio (Ingreso total / Unidades vendidas)
            # Sumamos todo primero para sacar un promedio ponderado real
            # estas son variables numericas 
            total_unidades = datos_prod['Unidades_vendidas'].sum()
            total_ingreso = datos_prod['Ingreso_total'].sum()
            total_costo = datos_prod['Costo_total'].sum()

            #estas tambien son variables numericas// calculos finales 
            if total_unidades > 0:
                precio_promedio = total_ingreso / total_unidades
                margen_promedio = (total_ingreso - total_costo) / total_ingreso
            else:
                precio_promedio = 0
                margen_promedio = 0

            # columnas de diseño
            col1, col2 = st.columns([1, 2]) # Columna 1 angosta (datos), Columna 2 ancha (gráfico)

            #metricas# hacer preguntas
            with col1:
                st.metric("Precio Promedio", f"${precio_promedio:,.0f}")
                st.metric("Margen Promedio", f"{margen_promedio:.2%}")
                st.metric("Unidades Vendidas", f"{total_unidades:,.0f}")

            with col2:
                # Gráfico de líneas de ventas mensuales con tendencia 
                fig, ax = plt.subplots(figsize=(10, 4))
                
                # Datos X e Y
                # Convertimos las fechas a números para poder calcular la tendencia
                x_fechas = datos_prod['Fecha']
                y_ventas = datos_prod['Unidades_vendidas']
                
                # Dibujar las ventas reales (Línea azul)// son los graficos
                #los graficos representan las ventas reales
                ax.plot(x_fechas, y_ventas, label="Ventas Reales", marker='o')
                
                # Calcular línea de tendencia (Regresión lineal simple es la validacion de datos matematicos)
                if len(datos_prod) > 1:
                    # Convertimos fechas a números ordinales para el cálculo matemático/
                    # como las fechas no son numericas se convierten a numeros ordinales
                    x_nums = x_fechas.map(pd.Timestamp.toordinal)
                    
                    # np.polyfit calcula la pendiente (z)
                    # pendiente positiva ventas en aumento// negativa ventas en descenso
                    z = np.polyfit(x_nums, y_ventas, 1)
                    #calcula los valores de y a partir de x usando la pendiente z
                    p = np.poly1d(z)
                    
                    # Dibujar línea de tendencia (Línea roja punteada)// muestra la direccion de las ventas
                    ax.plot(x_fechas, p(x_nums), "r--", label="Tendencia", alpha=0.8)

                # Configuraciones del gráfico
                ax.set_title("Evolución de Ventas Mensual")
                ax.set_xlabel("Fecha")
                ax.set_ylabel("Unidades")
                ax.grid(True, alpha=0.3)
                ax.legend()
                
                # Mostrar gráfico en Streamlit
                st.pyplot(fig)

else:
    st.info("sube el archivo 'con extension.csv' en la barra lateral izquierda.")