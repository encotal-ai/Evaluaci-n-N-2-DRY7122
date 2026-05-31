import requests

# 1. Configuración de la API
api_key = "eyJvcmciOiI1YjNjZTM1OTc4NTExMTAwMDFjZjYyNDgiLCJpZCI6IjhmZDEwZGQ0OWJjYTQwMmViYWNkMWUyYTI5NmI3NjU2IiwiaCI6Im11cm11cjY0In0="

def obtener_coordenadas(ciudad):
    """Convierte el nombre de una ciudad en coordenadas [Longitud, Latitud]"""
    url = f"https://api.openrouteservice.org/geocode/search?api_key={api_key}&text={ciudad}"
    respuesta = requests.get(url)
    if respuesta.status_code == 200 and respuesta.json()['features']:
        return respuesta.json()['features'][0]['geometry']['coordinates']
    return None

print("--- Calculadora de Rutas OpenRouteService ---")
print("Para salir del programa, ingrese 'q' en cualquier momento.\n")

# 2. Bucle principal
while True:
    origen = input("Ingrese la Ciudad de Origen: ")
    if origen.lower() == 'q':
        print("Saliendo del programa...")
        break
        
    destino = input("Ingrese la Ciudad de Destino: ")
    if destino.lower() == 'q':
        print("Saliendo del programa...")
        break

    # 3. Traducir nombres de ciudades a coordenadas
    coords_origen = obtener_coordenadas(origen)
    coords_destino = obtener_coordenadas(destino)

    if not coords_origen or not coords_destino:
        print("Error: No se encontraron las coordenadas de una de las ciudades. Intente nuevamente.\n")
        continue

    # 4. Petición de la ruta (Vehículo estándar)
    url_ruta = "https://api.openrouteservice.org/v2/directions/driving-car"
    
    # ORS exige pasar el Token en los Headers de autorización
    headers = {
        'Authorization': api_key,
        'Content-Type': 'application/json; charset=utf-8'
    }
    
    # Se envían las coordenadas y se pide la narrativa en español
    body = {
        "coordinates": [coords_origen, coords_destino],
        "language": "es" 
    }

    try:
        respuesta = requests.post(url_ruta, json=body, headers=headers)
        
        if respuesta.status_code == 200:
            datos_json = respuesta.json()
            resumen = datos_json['routes'][0]['summary']
            
            # --- CÁLCULOS ---
            # Distancia (ORS la entrega en metros, se divide por 1000 para kilómetros)
            distancia_km = resumen['distance'] / 1000
            
            # Tiempo (ORS entrega en segundos. Convertimos a Horas, Minutos, Segundos)
            tiempo_seg_total = resumen['duration']
            horas = int(tiempo_seg_total // 3600)
            minutos = int((tiempo_seg_total % 3600) // 60)
            segundos = int(tiempo_seg_total % 60)
            
            # Combustible (Estimación basada en rendimiento estándar de 12 km/l)
            rendimiento_km_l = 12.0
            combustible_litros = distancia_km / rendimiento_km_l
            
            # --- SALIDA REQUERIDA POR LA EVALUACIÓN ---
            print("\n" + "="*50)
            print(f"Ruta: {origen.capitalize()} -> {destino.capitalize()}")
            print(f"Distancia de viaje: {distancia_km:.2f} kilómetros")
            print(f"Duración del viaje: {horas:02d} horas, {minutos:02d} minutos y {segundos:02d} segundos")
            print(f"Combustible requerido: {combustible_litros:.2f} litros")
            print("="*50)
            
            # --- NARRATIVA DEL VIAJE ---
            print("\nNarrativa del viaje:")
            pasos = datos_json['routes'][0]['segments'][0]['steps']
            for paso in pasos:
                print("- " + paso['instruction'])
            print("="*50 + "\n")
            
        else:
            print(f"\nError de la API: {respuesta.status_code} - {respuesta.text}\n")
            
    except Exception as e:
         print(f"Error de conexión: {e}")