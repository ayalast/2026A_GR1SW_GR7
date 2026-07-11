#version 330 core
out vec4 FragColor;

in vec3 FragPos;

// Color base de la sombra plana (alpha = opacidad max)
uniform vec4 cubeColor;

// Linterna: dentro del cono la sombra se desvanece (iluminada)
uniform bool flashlightOn;
uniform vec3 flashPos;
uniform vec3 flashDir;
uniform float flashCutOff;      // cos(inner)
uniform float flashOuterCutOff; // cos(outer)
uniform float flashRange;       // distancia max efectiva

void main()
{
    float alpha = cubeColor.a;

    if (flashlightOn)
    {
        vec3 toFrag = FragPos - flashPos;
        float dist = length(toFrag);
        if (dist > 1e-4 && dist < flashRange)
        {
            vec3 rayDir = toFrag / dist;
            float theta = dot(rayDir, normalize(flashDir));
            float epsilon = flashCutOff - flashOuterCutOff;
            float intensity = clamp((theta - flashOuterCutOff) / max(epsilon, 1e-4), 0.0, 1.0);
            intensity = intensity * intensity;

            // Atenuacion por distancia (mismo espiritu que la linterna del juego)
            float atten = 1.0 / (1.0 + 0.018 * dist + 0.0045 * dist * dist);
            float lit = intensity * atten;
            lit = clamp(lit * 2.2, 0.0, 1.0); // dentro del haz: sombra casi desaparece

            alpha *= (1.0 - lit);
        }
    }

    if (alpha < 0.01)
        discard;

    FragColor = vec4(cubeColor.rgb, alpha);
}
