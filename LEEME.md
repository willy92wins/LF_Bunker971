# Refugio 971 · Koman R3

Montaje local para ChernarusPlus. El ZIP de juego contiene la carpeta completa para cliente y servidor. Se distribuye sin firmar. Conserva R2 aparte para volver atrás.

## Qué cambia

Las cuatro plantas usan 247 colocaciones de 61 modelos del propio DayZ. Cada colocación es una referencia estática dentro del modelo de su planta. El motor carga los recursos de la instalación de DayZ. El mod no crea 247 entidades de servidor, inventarios, puntos de botín ni medicamentos recogibles.

| Planta | Colocaciones | Cambios visibles |
|---|---:|---|
| 01 · Control | 71 | Dos posiciones de sacos, cajas, ordenadores, taquillas abiertas y cerradas, bancos y puesto de guardia |
| 02 · Mando | 53 | Escritorios con PC, radios, panel de radar y asientos. Se conserva la mesa de mapas |
| 03 · Habitabilidad y sanidad | 86 | Literas, comedor, camillas, carros, biombos, botiquines, monitor, armarios y material de laboratorio. Se conserva la mesa hidráulica con su lámpara |
| 04 · Armería | 37 | Cajas de munición, cajas militares y embalajes sobre bastidores, puesto de inventario y escritorio de radio |

Se mantienen el alumbrado rojo, el ambiente subterráneo y los accesos. Las pantallas rotas de los PC de DayZ sustituyen las antiguas, que simulaban estar encendidas. Se han recalculado las sombras de contacto de las zonas afectadas por el mobiliario.

## Instalación privada

1. Antes de cambiar de versión, deja a los personajes y objetos a salvo, fuera del búnker. Cierra la partida y el servidor de prueba. Guarda la carpeta anterior fuera de la lista de mods activos.
2. Usa la carpeta completa `@Refugio971_Koman` de R3 en cliente y servidor. En una instalación sin otros mods, el parámetro es `-mod=@Refugio971_Koman`. Con otros mods, añade esa carpeta una sola vez. No cargues R2, `LF971_Site17` u otro generador del mismo búnker a la vez.
3. Inicia ChernarusPlus. El mod coloca el conjunto, adapta las dos bocas de Koman y recorta solo las celdas (232, 993) y (232, 998). No requiere editar la misión, el WRP ni registrar un JSON. En el registro del servidor comprueba `[LFB971] holes a=1 b=1 middle=0 control=0` y `[LFB971] Spawner finished`.
4. Para volver atrás, deja de nuevo la zona despejada, cierra cliente y servidor y restaura la carpeta entera de R2. Una instalación con verificación de firmas necesitará la firma de los PBO y su clave pública. Esta entrega no se ha publicado.

## Recorrido

| Lugar | X | Z | Uso |
|---|---:|---:|---|
| Entrada | 1743,75 | 7451,25 | Baja hacia el norte. El lector está a la derecha del marco gris. |
| Caseta | 1743,75 | 7488,75 | La puerta se mueve a mano. La trampilla solo tiene pulsador interior. |

Lleva linterna o visión nocturna. Con una `PunchedCard` utilizable en la mano, apunta al lector. Cada apertura válida arruina la tarjeta. El pulsador rojo interior permite salir sin tarjeta. La puerta se cierra sola diez minutos después de abrir del todo.

El derrumbe interrumpe la escalera entre las plantas 2 y 3. Busca el conducto tras los servidores. Avanza agachado y toma la rampa hacia los barracones. Las bocas están sin señalizar. El pozo de emergencia mantiene los accesos desde las plantas 1 y 4. La trampilla se abre con el botón subterráneo y se cierra sola tras 60 segundos abierta. Despeja el paso antes de cada cierre.

## Archivos

- `LF_Bunker971.pbo` contiene las cuatro plantas revisadas y los dos accesos conservados de R2.
- `LF971_Koman.pbo` mantiene el terreno, la caseta, la colocación, el lector y el control de acceso de R2.
- `LF971_Interior.pbo` mantiene la iluminación y la oscuridad de R2.

La revisión prioriza la estética del juego y evita duplicar los muebles antiguos. El coste real en FPS depende de los modelos visibles y su nivel de detalle. Esta entrega no incluye una comparativa de rendimiento.
