# Backrooms – Grupo 7 (EPN)

Proyecto de Computacion Grafica. OpenGL + Assimp + miniaudio.

## Compilar

- Visual Studio, configuracion **Debug | x64**
- Abrir `2026A_GR1SW_GR7.vcxproj` y compilar
- Ejecutar desde la carpeta del proyecto (para que encuentre `models/`, `shaders/`, `sounds/`, `textures/`)

## Controles

| Tecla | Accion |
|-------|--------|
| WASD | Mover |
| Ctrl + W | Correr |
| Mouse | Mirar |
| F | Linterna |
| Esc | Pausa / continuar |
| L | Apagar / encender luces (en juego o en pausa) |
| M | Modo admiracion |
| R | Reiniciar la app (desde pausa) |
| Enter | Comenzar (menu) / continuar |

## Modos de luz

1. **Normal** – luces de techo por zonas, zumbido de fondo, musica a rachas  
2. **Blackout** – todo apagado, solo linterna  
3. **Admiracion** – luces rojas, alarma, monstruo “cerca”, sacudida al correr  

Se cambian desde el menu de pausa o con L / M.

## Carpetas

```
src/
  main.cpp           // carga, loop, input, modos de luz en juego
  audio_bgm.h/.cpp   // musica y efectos
  game_lights.h/.cpp // grilla de luces de techo y zonas
  game_ui.h/.cpp     // clicks de menu/pausa y reiniciar
shaders/       backrooms, basico, splash
models/        nivel y props
sounds/        musica, pasos, alarma, buzz, etc.
textures/      menus y UI
tools/         gen menus + smoke_check.py
```

## Codigo principal (`src/main.cpp`)

Sigue siendo el archivo mas grande (flujo del examen). Secciones:

1. Globals y estados  
2. Structs de instancias  
3. Utilidades y spawn  
4. Dibujo / sombras  
5. Colisiones  
6. Modos de luz (normal / blackout / admiracion)  
7. `main` (carga + loop)  
8. Callbacks  

Aparte:
- `audio_bgm` — BGM, SFX, telefono, voces, alarma, buzz  
- `game_lights` — grilla del techo  
- `game_ui` — hitboxes del menu y reinicio de la app  

Chequeo rapido (sin abrir la ventana):

```
python tools/smoke_check.py
```

## Notas

- `LIGHTING_FAST_LOAD` en `main.cpp`: si esta en `true`, salta props y menu (solo para debug de luces). Para la demo dejar **false**.
- El menu de pausa se genera con `tools/_gen_pause_menu.py` si hay que retocar el layout.
