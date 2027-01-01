# Refugio 971 (búnker de Koman)

Fuentes del búnker de cuatro plantas que va en FrontChernarus: `LF_Bunker971`, `LF971_Koman` y `LF971_Interior`.

- **R3** (primer commit): versión original de Astra. Su documentación sigue en `LEEME.md` y `EDICION.md`.
- **R4** revisó el interior en `LF_Bunker971`.
- **R5** añade los ajustes de acceso en `LF971_Koman`. Los otros dos PBO conservan las huellas de R4.

## Configuración de acceso en R5

Al iniciar la misión, el servidor crea `$profile:Bunker971.json`. El portón permanece abierto 600 segundos y la trampilla 60 a partir de la apertura completa. Cada tarjeta nueva permite un uso por defecto. Puedes ajustar los tiempos, los usos y el aviso al jugador sin editar el mod. Consulta la [guía](Extras/LEEME.md) y el [ejemplo](Extras/Bunker971.example.json).

Para actualizar desde R4 sustituye `LF971_Koman.pbo` y su firma en la distribución de cliente y servidor. Actualiza también `mod.cpp` y `Extras`. La clave pública y los XML de botín se mantienen. No hace falta borrar la persistencia.

## Qué cambia en la R4

| Planta | Colocaciones vanilla | Cambios |
|---|---:|---|
| 01 | 79 | Fuera el arco de escáner y los tornos; sacos terreros, mapa y tablones en lugar de pantallas |
| 02 | 79 | Equipos de radar en lugar de los servidores, dos mesas de mando en lugar de la mesa iluminada, mapas y tablones |
| 03 | 92 | Láminas de anatomía en lugar de pantallas, un monitor clínico en lugar de las consolas |
| 04 | 52 | Fuera los tres expositores de armas; obuses en palés y cajas de munición |

Los cuadros eléctricos y las radios son vanilla. La textura `contact971_as.paa` está horneada de nuevo en las zonas que cambian. Entradas, caseta, configuración y scripts son los de la R3.

En `LEEME.md`, donde dice que el conducto está «tras los servidores», ahora hay equipos de radar.

`LF_Bunker971.pbo` de la R4, sin firmar: SHA-256 `9dccaa65c4f176c67eeb5f21415ccf2e5d29125a07836ee1c232affad3a9d1a0`.

## Publicar y usar la R5

En inglés, el mod se llama **Bunker 971**. En español se presenta como **Refugio 971**. La carpeta de distribución es `@Bunker971`.

El mod autónomo se carga en cliente y servidor. Usa ChernarusPlus y pon una sola copia de los tres PBO. Si ya están en FrontChernarus no añadas otra. Los ficheros de misión son opcionales.

- [Guía del administrador](Extras/LEEME.md) · [Server owner guide](Extras/README.md)
- [Mapa de ubicación EN](Extras/Location-EN.jpg) · [Mapa de ubicación ES](Extras/Ubicacion-ES.jpg)
- [Plano del botín](Extras/Loot-plan.png) · [31 posiciones locales y de mundo](Extras/Loot.csv) · [XML de Koman](Extras/Koman)
- [Tráiler corto](Release/Bunker971-720p.mp4) · [Portada EN](Release/Workshop-EN.jpg) · [Portada ES](Release/Workshop.jpg) · [Seis capturas](Release/Screenshots)
- [Workshop, EN](Release/Workshop-EN.txt) · [Workshop, ES](Release/Workshop-ES.txt) · [DayZ Modders, EN](Release/DayZ-Modders-EN.txt) · [DayZ Modders, ES](Release/DayZ-Modders-ES.txt)

Para montar la carpeta de Workshop, copia los tres PBO de la R5 y sus firmas en `Addons/`, la clave pública correspondiente en `Keys/`, [mod.cpp](Release/mod.cpp) en la raíz y la carpeta [Extras](Extras) junto a `Addons/` y `Keys/`. El resto de `Release/` es material de difusión y control. Comprueba los PBO con [las huellas de la R5](Release/SHA256-R5.txt). La tabla `SHA256SUMS.txt` de la raíz identifica la R3 que usa la compilación.

El servidor crea el complejo tras verificar dos aberturas en el terreno. Los cuatro niveles quedan a 4,8, 9, 13,2 y 17,4 metros bajo la cota de referencia. Los márgenes usan materiales de Chernarus. La ubicación está fijada en Koman.

## Compilar

Pasos y requisitos en `EDICION.md`. **El repositorio no basta por sí solo:** la receta saca las dos bocas binarizadas y los materiales compartidos del PBO de la R3. Hay que poner la carpeta `@Refugio971_Koman` de la R3 junto a `Fuente_Koman`. Las huellas de sus tres PBO están en `SHA256SUMS.txt`.

Tampoco están aquí, a propósito:

- los PBO, las firmas y las claves;
- la escena `Refugio971_Koman_R3.blend` (159 MB, por encima del límite de GitHub).

## `herramientas_R4`

Los scripts con los que se hizo la R4, tal cual, con rutas fijas a `E:\Refugio971_R4`. Sirven de referencia: `layout.py` tiene la tabla de piezas añadidas, `edit.py` quita las piezas antiguas de los modelos, `aobake.py` y `aomerge.py` hornean las sombras, y `chk.py` busca solapes.

## Estado

Probado en el juego el 30-12-2026 en un servidor local: carga, se coloca, se ve en las cuatro plantas y las colisiones nuevas funcionan. Sin probar: el recorrido completo a pie y junto al resto del pack.
