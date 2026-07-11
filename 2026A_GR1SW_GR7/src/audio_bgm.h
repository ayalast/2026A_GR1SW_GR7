#pragma once

// Musica de fondo + SFX cortos (miniaudio). No bloquea el render loop.
//
// Modos BGM:
//   Menu/carga: loop continuo a volumen "lejos".
//   Juego: ~mitad de volumen + rachas aleatorias (estilo Minecraft).

bool AudioBgm_Init();
void AudioBgm_Shutdown();

// path relativo al working directory (ej. "sounds/S1.mp3")
// volume: 0.0 .. 1.0  (carga/menu ~0.045)
bool AudioBgm_PlayLoop(const char* path, float volume);

void AudioBgm_SetVolume(float volume);
void AudioBgm_Stop();
bool AudioBgm_IsPlaying();

// Al pulsar COMENZAR: baja volumen a la mitad y activa silencios/rachas.
void AudioBgm_EnterGameAmbient();
// Si vuelves al menu principal: loop continuo al volumen original.
void AudioBgm_EnterMenuLoop();

// Llamar cada frame con deltaTime (segundos).
// Si gameActive=true, actualiza tambien llamadas de telefono lejanas.
void AudioBgm_Update(float deltaTime, bool gameActive = false);

// SFX one-shot (ej. linterna on/off). Misma pista se puede re-disparar.
bool AudioBgm_PlaySfx(const char* path, float volume = 0.85f);

// Telefono a lo lejos: path del ring (un solo tono). En juego suena 4-6 rings
// por "llamada" y luego silencio largo aleatorio.
void AudioBgm_PhoneRingSetPath(const char* path);
void AudioBgm_PhoneRingReset(); // al entrar al juego / salir

// Voces lejanas (3 pistas con FX). Reproduccion aleatoria a volumen muy bajo.
void AudioBgm_DistantVoicesSet(const char* path0, const char* path1, const char* path2);
void AudioBgm_DistantVoicesReset();

// Loop de proximidad (monstruo). Cargar una vez; cada frame setear volumen 0..1.
// El archivo suele ser muy fuerte: usa volumen max muy bajo (ej. 0.04).
bool AudioBgm_ProximityLoad(const char* path);
void AudioBgm_ProximitySetVolume(float volume); // 0 = silencio (sigue en loop o se pausa)
void AudioBgm_ProximityStop();
