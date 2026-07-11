#version 330 core
out vec4 FragColor;

in vec3 FragPos;

// Color base de la sombra plana (alpha = opacidad max)
uniform vec4 cubeColor;

// Linterna: dentro del cono (y cerca) la sombra se anula
uniform bool flashlightOn;
uniform vec3 flashPos;
uniform vec3 flashDir;
uniform float flashCutOff;
uniform float flashOuterCutOff;
uniform float flashRange;

void main()
{
    float alpha = cubeColor.a;

    if (flashlightOn)
    {
        vec3 toFrag = FragPos - flashPos;
        float dist = length(toFrag);

        // Radio amplio: si la linterna apunta a esa zona del suelo, la sombra se va
        if (dist > 1e-4 && dist < flashRange)
        {
            vec3 rayDir = toFrag / dist;
            vec3 fdir = normalize(flashDir);
            float theta = dot(rayDir, fdir);

            // Cono mas ancho que el visual del haz para no dejar "sombra residual"
            float outer = min(flashOuterCutOff, cos(radians(42.0)));
            float inner = max(flashCutOff, cos(radians(22.0)));
            float epsilon = max(inner - outer, 1e-4);
            float intensity = clamp((theta - outer) / epsilon, 0.0, 1.0);
            intensity = intensity * intensity;

            float atten = 1.0 / (1.0 + 0.012 * dist + 0.0025 * dist * dist);
            float lit = clamp(intensity * atten * 3.5, 0.0, 1.0);

            // Cerca del jugador con linterna: anular casi seguro
            float nearKill = 1.0 - smoothstep(10.0, 18.0, dist);
            nearKill *= smoothstep(0.15, 0.55, max(theta, 0.0));
            lit = max(lit, nearKill);

            alpha *= (1.0 - lit);
        }
    }

    if (alpha < 0.02)
        discard;

    FragColor = vec4(cubeColor.rgb, alpha);
}
