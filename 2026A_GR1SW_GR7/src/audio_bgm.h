#pragma once

// Musica de fondo + SFX cortos (miniaudio). No bloquea el render loop.
//
// Mezcla de volumen (0..1):
//   Master * Music  -> BGM
//   Master * Sfx    -> pasos, linterna, telefono, voces, proximidad

bool AudioBgm_Init();
void AudioBgm_Shutdown();

// path relativo al working directory (ej. "sounds/S1.mp3")
// volume: 0.0 .. 1.0  (carga/menu ~0.045) — se multiplica por master*music
bool AudioBgm_PlayLoop(const char* path, float volume);

void AudioBgm_SetVolume(float volume); // volumen lineal directo al BGM (interno)
void AudioBgm_Stop();
bool AudioBgm_IsPlaying();

// Sliders de pausa (0..1). Actualizan BGM en vivo si esta sonando.
void AudioBgm_SetMasterVolume(float v);
void AudioBgm_SetMusicVolume(float v);
void AudioBgm_SetSfxVolume(float v);
float AudioBgm_GetMasterVolume();
float AudioBgm_GetMusicVolume();
float AudioBgm_GetSfxVolume();

// Al pulsar COMENZAR: baja volumen a la mitad y activa silencios/rachas.
void AudioBgm_EnterGameAmbient();
// Si vuelves al menu principal: loop continuo al volumen original.
void AudioBgm_EnterMenuLoop();

// true = silencio total de BGM (modo luces apagadas). false = reanuda rachas de juego.
void AudioBgm_SetBlackoutMute(bool mute);

// Llamar cada frame con deltaTime (segundos).
// Si gameActive=true, actualiza tambien llamadas de telefono / voces lejanas.
void AudioBgm_Update(float deltaTime, bool gameActive = false);

// SFX one-shot (ej. linterna on/off). volume se multiplica por master*sfx.
bool AudioBgm_PlaySfx(const char* path, float volume = 0.85f);

// Telefono a lo lejos
void AudioBgm_PhoneRingSetPath(const char* path);
void AudioBgm_PhoneRingReset();

// Voces lejanas (3 pistas con FX)
void AudioBgm_DistantVoicesSet(const char* path0, const char* path1, const char* path2);
void AudioBgm_DistantVoicesReset();

// Loop de proximidad (monstruo)
bool AudioBgm_ProximityLoad(const char* path);
// volume 0..1 se multiplica por master*sfx
void AudioBgm_ProximitySetVolume(float volume);
void AudioBgm_ProximityStop();
