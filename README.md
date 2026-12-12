Ciudad Agrícola 3D — Versión 1.0

Aplicación interactiva en Streamlit que visualiza la maqueta original maqueta_ciudad_agricola.stl y añade capas demostrativas animadas: vehículos, personas, árboles con movimiento por viento y canales de agua/riego.

Estructura

```text
ciudad_agricola_3d/
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
├── .streamlit/
│   └── config.toml
└── assets/
    └── maqueta_ciudad_agricola.stl
```

Ejecutar localmente

Requiere Python 3.10 o superior.

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

La escena 3D descarga Three.js, STLLoader y OrbitControls desde jsDelivr; se requiere conexión a internet en el navegador.

Publicar en GitHub y Streamlit Community Cloud

1. Crea un repositorio GitHub, por ejemplo ciudad-agricola-3d.
2. Sube todos los archivos y carpetas de este proyecto, incluida la carpeta assets y el STL.
3. En Streamlit Community Cloud selecciona Create app, conecta el repositorio, rama main y archivo principal app.py.
4. Despliega la aplicación.

Controles

· Arrastrar con botón izquierdo: orbitar la cámara.
· Rueda: zoom.
· Arrastrar con botón derecho: desplazar.
· Panel lateral: activar capas, iluminación, viento y velocidad.
· Botones sobre la escena: pausar/reanudar y volver a la vista inicial.

Notas técnicas y límites de la versión 1.0

· La geometría STL se carga como malla original; se centra para facilitar la navegación, sin remodelarla ni simplificarla.
· El archivo no especifica unidades. La aplicación informa las dimensiones en unidades STL, sin asumir milímetros o metros.
· Los objetos animados son capas demostrativas independientes. Sus posiciones no se han ajustado a caminos, parcelas o edificios detectados en la maqueta.
· Los canales de agua son representaciones visuales; no simulan todavía caudal, presión, infiltración ni hidráulica real.
· Los vehículos y peatones se desplazan por trayectorias de demostración, no por una red vial reconocida automáticamente.
· Three.js se sirve desde CDN, por lo que el navegador necesita internet.

Próximas mejoras recomendadas

1. Calibrar unidades y orientación con medidas reales.
2. Definir zonas transitables, parcelas agrícolas y corredores de riego sobre la maqueta.
3. Colocar modelos 3D más detallados y animaciones con rutas específicas.
4. Integrar datos meteorológicos y sensores para un gemelo digital basado en datos reales.
