# Edición de Koman R3

## Mover el mobiliario

Abre `Blender/Refugio971_Koman_R3.blend` en Blender 5.1. Cada unidad representa un metro. Las cuatro colecciones «VANILLA · referencias DayZ» contienen guías simplificadas. La posición, el origen y el giro de cada una definen dónde se ve el modelo instalado en DayZ. Sus mallas de referencia no se renderizan ni se exportan como mobiliario del mod. La forma que verás en el juego se puede consultar en la galería.

1. En modo Objeto selecciona la guía. Usa G para moverla y R Z para girarla. Puedes duplicarla o eliminarla. Conserva escala 1 y el origen del modelo. Mantén cada guía como hija directa de la raíz de la planta, de `lfb971_l01` a `lfb971_l04`. Al cambiarla de planta ajusta la altura y conserva la orientación local. Mueve también los objetos que reposen sobre la mesa o estante.
2. En el editor de texto ejecuta el bloque integrado `Exportar_decoracion_971.py`. Se crea `export_971/vanilla_FECHA_HORA/decoracion.json` junto a la escena, salvo que hayas definido `LF971_EXPORT`. Guarda la versión anterior del JSON y coloca la nueva en `Fuente_Koman/decoracion.json`.
3. Recompila las plantas con la receta siguiente. Las guías y referencias apuntan a la biblioteca instalada. No distribuyas las carpetas temporales de compilación. Si desplazas mobiliario grande, revisa las sombras de contacto. La textura `contact971_as.paa` está horneada para la distribución entregada. Al mover los muebles el JSON no vuelve a calcular esa textura.

## Recompilar

Usa Windows, Python 3.10 o posterior, py3d para DayZ con soporte de `LOD.add_proxy` en espacio de motor y DayZ Tools. Monta en P la unidad de trabajo extraída o define `DAYZ_PROJECT_DRIVE` con la raíz que contenga `bin` y `dz`. Si las herramientas están fuera de la ruta habitual de Steam, define `DAYZ_TOOLS_BIN` con la ruta de su carpeta Bin. Mantén `@Refugio971_Koman` junto a `Fuente_Koman`.

Desde `Fuente_Koman` ejecuta

```powershell
python -B build_ground.py
```

La receta prepara copias de las cuatro plantas, añade las referencias de `decoracion.json` con `apply_stock.py`, recupera los accesos y materiales compartidos del PBO adjunto, binariza y empaqueta. Por eso los MLOD de `src` se abren sin la decoración vanilla. Usa las copias de `input/LF_Bunker971/models` del directorio de compilación para inspeccionar sus proxies en Object Builder. El PBO y su recibo `bunker.json` se generan en una carpeta nueva bajo `build`. Se puede elegir otra raíz de compilación con `LF971_BUILD_ROOT`. Verifica el resultado antes de actualizar la instalación.

`python -B build_koman.py` recompila aparte la caseta, los scripts del sitio y las reglas de acceso si modificas esa parte. Para una edición de mobiliario basta con sustituir `LF_Bunker971.pbo` en una copia de la versión R3. Conserva los otros dos PBO.

## Arquitectura

El eje X local positivo apunta al norte en Koman. El fotograma 1 muestra las puertas cerradas, el 42 el paso abierto y el 128 el retorno al reposo. La animación de trabajo comprime los tiempos de espera. Respeta las selecciones de interacción, el soporte `reader_station` y las coordenadas del lector de `LF971_Koman/scripts/5_Mission/Map.c`.

`Exportar_971.py` exporta por separado los seis módulos de arquitectura a JSON. Los cambios estructurales se deben trasladar a los LOD de los MLOD fuente. La receta de R3 conserva las dos bocas binarizadas del PBO adjunto. La caseta tiene su propio MLOD. `LF971_Interior` conserva la fuente del ambiente como referencia.
