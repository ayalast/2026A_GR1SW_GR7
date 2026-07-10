#version 330 core
out vec4 FragColor;

struct DirLight {
    vec3 direction;
    vec3 ambient;
    vec3 diffuse;
    vec3 specular;
};

struct PointLight {
    vec3 position;
    float constant;
    float linear;
    float quadratic;
    vec3 ambient;
    vec3 diffuse;
    vec3 specular;
};

struct SpotLight {
    vec3 position;
    vec3 direction;
    float cutOff;
    float outerCutOff;
    float constant;
    float linear;
    float quadratic;
    vec3 ambient;
    vec3 diffuse;
    vec3 specular;
};

#define NR_POINT_LIGHTS 120

in vec3 FragPos;
in vec3 Normal;
in vec2 TexCoords;

uniform vec3 viewPos;
uniform DirLight dirLight;
uniform PointLight pointLights[NR_POINT_LIGHTS];
uniform int numActivePointLights;
uniform SpotLight spotLight;

uniform sampler2D texture_diffuse1;
uniform sampler2D texture_specular1;
uniform float shininess;
uniform bool use_specular_map;

vec3 CalcDirLight(DirLight light, vec3 normal, vec3 viewDir, vec3 albedo);
vec3 CalcPointLight(PointLight light, vec3 normal, vec3 fragPos, vec3 viewDir, vec3 albedo, bool isCeiling);
vec3 CalcSpotLight(SpotLight light, vec3 normal, vec3 fragPos, vec3 viewDir, vec3 albedo);

void main()
{
    vec3 albedo = vec3(texture(texture_diffuse1, TexCoords));
    vec3 norm = normalize(Normal);

    // Techo: caras traseras o normales mirando hacia abajo
    bool isCeiling = (!gl_FrontFacing) || (norm.y < -0.45);
    if (!gl_FrontFacing)
        norm = -norm;
    if (isCeiling && norm.y > 0.0)
        norm = -norm;

    // Suelo: normal hacia arriba
    bool isFloor = (!isCeiling) && (norm.y > 0.55);
    // Paredes: criterio amplio (algunas normales del mesh no son 100% verticales)
    bool isWall = (!isCeiling) && (!isFloor) && (abs(norm.y) < 0.72);

    // =====================================================================
    // WALLPAPER SIN "PANAL DE ABEJA"
    // El PNG de flechas tiene mucho contraste local; con la luz se lee como
    // panal. Aplanamos el patron en TODAS las paredes (mismo look suave).
    // Media del Material.001_baseColor (olivo Backrooms).
    // =====================================================================
    if (isWall)
    {
        const vec3 wallAvg = vec3(0.561, 0.524, 0.260);
        // 1) Acercar al color medio del wallpaper (mata el golpe del patron)
        albedo = mix(wallAvg, albedo, 0.34);
        // 2) Aplastar contraste residual alrededor de la luminancia del texel
        float aL = max(dot(albedo, vec3(0.299, 0.587, 0.114)), 1e-4);
        albedo = vec3(aL) + (albedo - vec3(aL)) * 0.40;
        // 3) Un toque mas hacia el olivo medio (uniforme entre muros)
        albedo = mix(wallAvg, albedo, 0.72);
    }

    vec3 viewDir = normalize(viewPos - FragPos);

    // Paredes: iluminar en "blanco" y reaplicar albedo ya suavizado
    // -> la luz solo cambia brillo; el patron ya no se re-exalta
    vec3 shadeAlbedo = isWall ? vec3(1.0) : albedo;

    vec3 result = CalcDirLight(dirLight, norm, viewDir, shadeAlbedo);

    int lightsToCount = numActivePointLights;
    if (lightsToCount > NR_POINT_LIGHTS)
        lightsToCount = NR_POINT_LIGHTS;

    // Point lights aparte: luego limitamos energia (evita pared final "blanca sobrenatural"
    // cuando 20-40 focos se suman cerca del jugador).
    vec3 pointAccum = vec3(0.0);
    for (int i = 0; i < lightsToCount; i++)
        pointAccum += CalcPointLight(pointLights[i], norm, FragPos, viewDir, shadeAlbedo, isCeiling);

    // Soft-knee: deja lit agradable pero no deja que se dispare a blanco puro
    {
        float pLuma = max(dot(pointAccum, vec3(0.299, 0.587, 0.114)), 0.0);
        // Hasta ~0.75 se mantiene casi lineal; por encima comprime fuerte
        float knee = 0.72;
        float compress = (pLuma <= knee)
            ? pLuma
            : knee + (pLuma - knee) / (1.0 + (pLuma - knee) * 2.4);
        // Tope blando adicional
        compress = compress / (1.0 + compress * 0.55);
        float scale = (pLuma > 1e-5) ? (compress / pLuma) : 1.0;
        // Techo puede ser un poco mas brillante (paneles); paredes/suelo mas controlados
        if (!isCeiling)
            scale *= 0.92;
        pointAccum *= scale;
    }
    result += pointAccum;

    result += CalcSpotLight(spotLight, norm, FragPos, viewDir, shadeAlbedo);

    // Reaplicar wallpaper suavizado * brillo de la luz (sin reintroducir contraste)
    if (isWall)
    {
        float lightAmt = max(dot(result, vec3(0.299, 0.587, 0.114)), 0.0);
        // Tinte de luz casi neutro (evita teñir distinto cada muro)
        result = albedo * lightAmt;
    }

    float distToCamera = length(viewPos - FragPos);

    // --- Paneles de techo: DEBEN coincidir con la iluminacion del ambiente ---
    // Problema: el albedo blanco del mesh se sigue leyendo "encendido" al fondo del
    // pasillo aunque paredes/suelo ya esten negros (niebla + pocas luces activas).
    // Juan: si el fondo esta oscuro, los focos del techo tambien deben verse apagados.
    if (isCeiling)
    {
        float litAmount = length(result);
        // Umbral mas estricto: residual de dirLight/fill no enciende paneles
        float litMask = smoothstep(0.08, 0.28, litAmount);

        // Texels muy claros = panel fluorescente (vs rejilla gris del techo)
        float luma = dot(albedo, vec3(0.299, 0.587, 0.114));
        float panelMask = smoothstep(0.55, 0.82, luma);

        // Visibilidad por distancia: se apagan LEJOS y con transicion LARGA/suave
        // (antes empezaba ~32u y se sentia "pop" al caminar; ahora ~70..150u)
        float nearVis = 1.0 - smoothstep(70.0, 150.0, distToCamera);
        // Curva un poco mas suave (menos brusco en el medio del rango)
        nearVis = nearVis * nearVis * (3.0 - 2.0 * nearVis); // smoothstep-like ease

        // Solo brillan si HAY luz real cerca Y estan a distancia legible
        float glow = litMask * nearVis;

        // Boost + auto-emision SOLO con glow (moderado: no blanquear techo al pegarte)
        result *= mix(1.0, 1.45, glow * panelMask);
        result += albedo * 0.32 * glow * panelMask;

        // Sin glow: paneles casi negros (apagados), rejilla tambien baja
        float darkPanel = 1.0 - glow;
        result *= mix(1.0, mix(0.40, 0.035, panelMask), darkPanel);

        // Extincion extra del techo: mas lejos y mas gradual que antes
        float ceilExtinct = smoothstep(85.0, 165.0, distToCamera);
        result *= (1.0 - ceilExtinct * 0.88);
    }

    // Relleno minimo (paredes: mismo albedo ya suavizado)
    if (!isCeiling)
    {
        float fill = isFloor ? 0.014 : 0.020;
        result += albedo * fill;
    }

    // Paredes: forzar otra vez albedo suavizado * luminancia (nada de panal residual)
    if (isWall)
    {
        float aL = max(dot(albedo, vec3(0.299, 0.587, 0.114)), 1e-4);
        float rL = max(dot(result, vec3(0.299, 0.587, 0.114)), 0.0);
        result = albedo * (rL / aL);
    }

    // Niebla a distancia
    float fogStart = 75.0;
    float fogEnd = 165.0;
    float fogFactor = smoothstep(fogStart, fogEnd, distToCamera);
    result = mix(result, vec3(0.0), fogFactor);

    // Tone map por luminancia (no por canal: no reintroduce panal)
    float lumaIn = max(dot(result, vec3(0.299, 0.587, 0.114)), 1e-5);
    float mapped = (lumaIn / (lumaIn + 0.62)) * 1.22;
    mapped = min(mapped, 0.92 + mapped * 0.06);
    result = result * (mapped / lumaIn);
    result = clamp(result, 0.0, 1.0);

    FragColor = vec4(result, 1.0);
}

vec3 CalcDirLight(DirLight light, vec3 normal, vec3 viewDir, vec3 albedo)
{
    vec3 lightDir = normalize(-light.direction);
    // Half-Lambert: suaviza bordes duros en paredes (menos triangulos negros)
    float ndotl = dot(normal, lightDir);
    float diff = ndotl * 0.5 + 0.5;
    diff = diff * diff;

    vec3 reflectDir = reflect(-lightDir, normal);
    float spec = pow(max(dot(viewDir, reflectDir), 0.0), shininess);
    vec3 ambient = light.ambient * albedo;
    vec3 diffuse = light.diffuse * diff * albedo;
    vec3 specularValue = use_specular_map ? vec3(texture(texture_specular1, TexCoords)) : vec3(0.1);
    vec3 specular = light.specular * spec * specularValue;
    return (ambient + diffuse + specular);
}

vec3 CalcPointLight(PointLight light, vec3 normal, vec3 fragPos, vec3 viewDir, vec3 albedo, bool isCeiling)
{
    vec3 toLight = light.position - fragPos;
    float distance = length(toLight);
    vec3 lightDir = toLight / max(distance, 1e-4);
    float ndotl = dot(normal, lightDir);

    bool isWall = (!isCeiling) && (abs(normal.y) < 0.72);
    bool isFloorSurf = (!isCeiling) && (normal.y > 0.55);

    float diff;
    float shape = 1.0; // 1 = forma neutra; en paredes baja en el borde del charco circular

    if (isCeiling || normal.y < -0.35)
    {
        // Techos: wrap estable (paneles legibles sin invadir dark vecino)
        float wrap = max(ndotl, 0.0) * 0.40 + 0.60;
        float ceilDiff = wrap * 0.55;
        if (light.position.y <= fragPos.y + 0.75)
            ceilDiff = max(ceilDiff, 0.48);
        float hl = ndotl * 0.5 + 0.5;
        hl = hl * hl;
        diff = max(hl * 0.35, ceilDiff);
    }
    else if (isWall)
    {
        // ============================================================
        // PAREDES: charcos REDONDOS (no triangulos / cuñas de Lambert)
        //
        // Causa del triangulo: N·L de una luz de TECHO en una pared
        // vertical genera isolineas diagonales. Se multiplica por la
        // atenuacion y se lee como "triangulo negro".
        //
        // Fix geometrico: proyectar la luz sobre el plano de la pared y
        // usar distancia RADIAL en ese plano (isolineas circulares).
        // El N·L solo aporta un facing muy suave (casi isotropico).
        // ============================================================
        float planeOff = abs(dot(toLight, normal));           // luz -> plano pared
        vec3 onPlane = toLight - normal * dot(toLight, normal);
        float radial = length(onPlane);                       // radio en la pared

        // Radio blando del charco (crece un poco si la luz esta lejos del muro)
        float sigma = 5.2 + planeOff * 0.42;
        // Gauss suave: centro brillante, borde redondo (no cuchilla)
        float circle = exp(-(radial * radial) / (2.0 * sigma * sigma));
        // Cola suave (1 cerca del centro, 0 lejos) — evita bordes duros al sumar varias luces
        float outer = 1.0 - smoothstep(sigma * 0.9, sigma * 2.4, radial);

        shape = max(circle, outer * 0.40);
        shape = clamp(shape, 0.0, 1.0);

        // Facing suave (no triangular) pero sin ser casi flat (eso sumaba blanco)
        float facing = 0.55 + 0.45 * max(ndotl, 0.0);
        diff = facing;
    }
    else if (isFloorSurf)
    {
        // Suelo: half-Lambert suave (menos critico que paredes)
        float hl = ndotl * 0.5 + 0.5;
        diff = hl * hl;
        // leve redondeo radial desde la proyeccion vertical de la luz
        float horiz = length(vec2(toLight.x, toLight.z));
        float floorCircle = exp(-(horiz * horiz) / (2.0 * 7.5 * 7.5));
        shape = mix(0.55, 1.0, floorCircle);
    }
    else
    {
        float hl = ndotl * 0.5 + 0.5;
        diff = hl * hl;
    }

    vec3 reflectDir = reflect(-lightDir, normal);
    float spec = pow(max(dot(viewDir, reflectDir), 0.0), shininess);

    // Atenuacion fisica (params CPU). En paredes suavizamos un poco el exponente
    // para que mande la forma circular del plano, no el corte quadratico.
    float attenPhys = 1.0 / (light.constant + light.linear * distance
                           + light.quadratic * (distance * distance));
    float attenuation = isWall ? pow(max(attenPhys, 1e-6), 0.82) : attenPhys;

    // Ambient/diff con mascara circular en paredes; ambient un poco mas bajo en muro
    // (muchas luces sumando ambient isotropico era la causa del blanco en pared final)
    float ambShape = isWall ? mix(0.35, 0.85, shape) : 1.0;
    float difShape = isWall ? shape : shape;

    vec3 ambient = light.ambient * albedo * attenuation * ambShape;
    vec3 diffuse = light.diffuse * diff * albedo * attenuation * difShape;
    // En paredes (albedo blanco de shade) el specular no aporta "panal"; igual lo bajamos
    // para no crear brillos que marquen el patron de flechas.
    vec3 specularValue = use_specular_map ? vec3(texture(texture_specular1, TexCoords)) : vec3(0.1);
    float specMul = isWall ? 0.08 : 1.0;
    vec3 specular = light.specular * spec * specularValue * attenuation * difShape * specMul;
    return (ambient + diffuse + specular);
}

vec3 CalcSpotLight(SpotLight light, vec3 normal, vec3 fragPos, vec3 viewDir, vec3 albedo)
{
    // Direccion del fragmento visto DESDE la linterna (eje del cono)
    vec3 toFrag = fragPos - light.position;
    float distance = length(toFrag);
    if (distance < 1e-4)
        return vec3(0.0);

    vec3 spotDir = normalize(light.direction);
    vec3 rayDir = toFrag / distance;

    // Angulo del cono: esto debe dominar el "circulo" (sigue la mirada)
    float theta = dot(rayDir, spotDir);
    float epsilon = light.cutOff - light.outerCutOff;
    float intensity = clamp((theta - light.outerCutOff) / max(epsilon, 1e-4), 0.0, 1.0);
    // Curva mas marcada en el centro para que el circulo interior se note al mirar
    intensity = intensity * intensity;

    // Si esta fuera del cono exterior, cero
    if (intensity <= 0.0)
        return vec3(0.0);

    // Iluminacion de superficie (desde frag hacia la luz)
    vec3 lightDir = -rayDir;
    float ndotl = max(dot(normal, lightDir), 0.0);
    // Un poco de wrap para no dejar agujeros negros en paredes de frente
    float diff = ndotl * 0.75 + 0.25;

    vec3 reflectDir = reflect(-lightDir, normal);
    float spec = pow(max(dot(viewDir, reflectDir), 0.0), shininess);

    // Atenuacion por distancia: mas suave para que el angulo mande sobre el "punto mas cercano a la camara"
    float attenuation = 1.0 / (light.constant + light.linear * distance + light.quadratic * (distance * distance));
    // Refuerzo angular extra: el hotspot sigue el centro del cono, no el pie de la normal a la pared
    float core = smoothstep(light.outerCutOff, light.cutOff, theta);
    core = core * core;

    vec3 ambient = light.ambient * albedo;
    vec3 diffuse = light.diffuse * diff * albedo;
    vec3 specularValue = use_specular_map ? vec3(texture(texture_specular1, TexCoords)) : vec3(0.1);
    vec3 specular = light.specular * spec * specularValue;

    float gain = attenuation * intensity * (0.55 + 0.45 * core);
    ambient *= gain;
    diffuse *= gain;
    specular *= gain;
    return (ambient + diffuse + specular);
}
