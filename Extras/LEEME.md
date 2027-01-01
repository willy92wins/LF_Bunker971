# Refugio 971 · Guía del administrador

**Koman, ChernarusPlus · R5**

Cuatro plantas enterradas en el terreno de Chernarus. Las dos aberturas miden 7,5 m de lado. El emplazamiento y sus alturas están definidos para Koman.

La carpeta `Extras` del mod está junto a `Addons` y `Keys`. Encontrarás las tres plantillas XML en `Extras/Koman`.

[Mapa de ubicación](Ubicacion-ES.jpg) · [Plano de botín](Loot-plan.png) · [English guide](README.md)

## Instalación

1. Guarda una copia de la misión y la persistencia. Deja la zona libre de jugadores, vehículos y bases. Revisa si otro mod cambia el terreno, coloca objetos o define zonas subterráneas en esas coordenadas.
2. Carga la misma versión en cliente y servidor mediante `-mod`. Si tu carpeta se llama `@Bunker971`, añade ese nombre a la lista existente. Conserva juntos los tres PBO. Evita duplicarlos si ya cargas FrontChernarus u otra edición del refugio.
3. Copia la clave pública `Return0.bikey` en la carpeta `keys` del servidor solo si confías en esa firma. Otros mods de La Frontera utilizan la misma clave. Comprueba cualquier fichero del mismo nombre antes de reemplazarlo.
4. Arranca en una copia de pruebas de ChernarusPlus. El sitio se coloca solo. No necesita cambiar el WRP, editar init.c, lanzar un segundo generador ni añadir zonas de oscuridad a la misión.
5. Busca `[LFB971] holes a=1 b=1 middle=0 control=0`, `mounted=1` y `Spawner finished` en el registro de scripts del servidor. Si ves `placement aborted`, comprueba el mapa, los PBO y los conflictos de terreno. Revisa las bocas y las cuatro plantas en el juego.

| Acceso | X | Z | Uso |
|---|---:|---:|---|
| Escaleras en el bosque | 1743,75 | 7451,25 | Baja hacia el norte y usa una PunchedCard en el lector del lado derecho. |
| Caseta | 1743,75 | 7488,75 | La puerta de madera se abre a mano. La trampilla se acciona desde abajo. |

Un pulsador interior permite salir sin tarjeta. El derrumbe corta la escalera entre las plantas 02 y 03. Pasa agachado por la ventilación tras los equipos de radar. Desde la 04 puedes volver a la 01 por la escalera vertical del pozo. Pulsa el mando rojo del rellano y sube a la caseta.

## Configurar el portón, la trampilla y la tarjeta

El primer arranque crea **Bunker971.json** en la carpeta de perfiles del servidor indicada por `-profiles`. Con `-profiles=ServerProfile`, por ejemplo, edita `ServerProfile/Bunker971.json`. Para cambiar los valores, detén el servidor, guarda el archivo y vuelve a arrancar. También puedes copiar [el ejemplo](Bunker971.example.json) al perfil antes del primer arranque y renombrarlo a `Bunker971.json`. Los jugadores no necesitan este archivo.

| Ajuste | Por defecto | Qué controla |
|---|---:|---|
| `DoorOpenSeconds` | 600 | Segundos que permanece abierto el portón tras usar el lector o el pulsador interior. |
| `HatchOpenSeconds` | 60 | Segundos que permanece abierta la trampilla tras pulsar el botón del rellano. |
| `PunchedCardUses` | 1 | Máximo de lecturas válidas de una tarjeta nueva, de 1 a 100. |
| `ShowRemainingUses` | 1 | Muestra al jugador los usos que le quedan cuando la tarjeta admite varios. Con 0 se oculta el aviso. |

Usa segundos enteros de 1 a 86400. El tiempo empieza cuando el portón o la trampilla termina de abrirse. Deja margen para subir la escalera. La puerta de madera de la caseta es manual.

Las lecturas rechazadas no gastan usos. Cada apertura válida desgasta la tarjeta hasta que queda en la mano en estado Ruined. DayZ guarda el desgaste en la propia tarjeta, incluso al reiniciar o cambiar de dueño. Una tarjeta dañada puede tener menos usos. Si cambias el límite, se aplica a la proporción de salud que le quede. Este ajuste solo afecta al lector del Refugio 971.

Para dejar el portón abierto tres minutos y dar tres usos a cada tarjeta nueva, cambia `DoorOpenSeconds` a `180` y `PunchedCardUses` a `3`. Busca `[LFB971] DoorOpenSeconds=` en el registro de scripts del servidor para ver los valores aplicados. Si falta un número o está fuera de rango, ese ajuste vuelve al valor por defecto. Si el archivo no se puede leer o el JSON está roto, se aplican todos los valores por defecto. El mod conserva el archivo existente.

## Botín opcional

Los muebles son decorativos. La plantilla ofrece **31 posiciones posibles y un máximo conjunto de diez objetos**, sujeto a la economía y las existencias de tu servidor.

| Planta | Uso | Posiciones | Máximo |
|---|---|---:|---:|
| 01 · Control | Military | 8 | 2 |
| 02 · Mando | Military | 8 | 2 |
| 03 · Habitaciones y sanidad | Medic | 8 | 3 |
| 04 · Armería | Military | 7 | 3 |

[Plano de posiciones](Loot-plan.png) · [Coordenadas locales y del mundo](Loot.csv). El punto 03-02 es el segundo de la planta 03. El orden es X, Y, Z y la altura es Y. Para cambiar el reparto, modifica los XML. El CSV y el plano son referencias.

**Al editar posiciones**, usa las columnas de la tabla correspondientes a cada sistema. La planta está girada en Koman.

- `local_x/y/z` son las coordenadas del modelo que ves en el plano.
- `world_x/y/z` son las coordenadas reales del mapa, útiles para inspeccionar el punto.
- `ce_x/y/z` son las tres cifras que van en el atributo `pos` de cada `point` en mapgroupproto.xml. Para este emplazamiento equivalen a Z local, Y local y el negativo de X local. Mantén la orientación exportada de mapgrouppos.xml.

El primer punto de la planta 01 tiene en el XML `-2.50 0.03 11.35` y su centro en el mundo es `1746.25 286.218 7458.65`. Un objeto puede quedar ligeramente desplazado dentro de su radio.

### Preparar las copias con Python 3.10 o posterior

Desde la carpeta `Extras`, indica la misión y una carpeta de salida **nueva y fuera de la misión**.

```powershell
python merge.py "D:\Server\mpmissions\dayzOffline.chernarusplus" "D:\Preparacion\Koman"
```

Si también quieres el ejemplo de tarjeta en comisarías, añade `--card` al final del comando antes de ejecutarlo. Comprueba si ya la defines en otros archivos CE. El script solo detecta duplicados en los ficheros que abre. Conserva el original y crea copias completas. Revisa el resultado y detén el servidor de pruebas antes de copiar los archivos a sus rutas correspondientes.

### Instalación manual

Copia los elementos de la tabla dentro de la raíz que ya existe. **Nunca sustituyas los XML completos de la misión por los fragmentos de Koman.**

| Archivo de Koman | Destino de la misión | Elementos que se añaden |
|---|---|---|
| mapgroupproto.xml | mapgroupproto.xml | Cuatro group dentro de prototype |
| mapgrouppos.xml | mapgrouppos.xml | Cuatro group dentro de map |
| types.xml, opcional | db/types.xml | El type PunchedCard dentro de types |

Si ya exportaste las posiciones con el búnker cargado, comprueba los cuatro nombres antes de añadirlos. En este emplazamiento debe haber un grupo por planta en cada archivo.

La copia vanilla de ChernarusPlus utilizada no incluye la tarjeta en types.xml. Puedes repartirla mediante tus propios eventos o usar el ejemplo de Police. El ejemplo pide tres en el mapa, con mínimo uno, reposición de una hora y vida de cuatro horas. Requiere puntos de tipo Police elegibles. Los grupos del refugio usan Military y Medic.

## Comprobación y vuelta atrás

Revisa el registro de la economía y las salas una vez poblada la misión de pruebas. Una sala vacía también puede indicar falta de stock o filtros incompatibles. Lleva luz o NVG. Prueba la entrada con una tarjeta válida y una arruinada, y comprueba la salida. Despeja los cierres automáticos.

Para retirar el mod, saca primero a los jugadores y sus pertenencias. Detén el servidor, restaura los XML anteriores y quita esta copia de ambas listas de mods. Conserva la clave pública si otros mods la utilizan. Recupera la copia de persistencia correspondiente si fuera necesario. No borres la persistencia de producción para probar el botín.
