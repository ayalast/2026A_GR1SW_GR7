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
// true = muros del nivel Backrooms. false = props (escritorio, cajas, etc.)
uniform bool applyLevelWallpaper;

vec3 CalcDirLight(DirLight light, vec3 normal, vec3 viewDir, vec3 albedo);
vec3 CalcPointLight(PointLight light, vec3 normal, vec3 fragPos, vec3 viewDir, vec3 albedo, bool isCeiling);
vec3 CalcSpotLight(SpotLight light, vec3 normal, vec3 fragPos, vec3 viewDir, vec3 albedo);

void main()
{
    // Referencias Backrooms: wallpaper mate/suave (no panal). 1.0=panal | ~0.45=mate ref
    const float WALL_PATTERN_STRENGTH = 0.48;

    vec3 albedo = vec3(texture(texture_diffuse1, TexCoords));
    vec3 norm = normalize(Normal);

    // Invertir back-face PRIMERO; techo solo por normal (no gl_FrontFacing).
    if (!gl_FrontFacing)
        norm = -norm;

    bool isCeiling = (norm.y < -0.45);
    bool isFloor   = (norm.y > 0.55);
    bool isWall    = (!isCeiling) && (!isFloor);
    // Wallpaper SOLO en el mapa; no cajones/rollos de props
    bool levelWall = applyLevelWallpaper && isWall;

    if (levelWall)
    {
        float aL = max(dot(albedo, vec3(0.299, 0.587, 0.114)), 1e-4);
        vec3 chroma = albedo / aL;
        float softL = mix(0.52, aL, WALL_PATTERN_STRENGTH);
        albedo = chroma * softL;
    }

    vec3 viewDir = normalize(viewPos - FragPos);

    // levelWall: luz en blanco + reaplicar albedo. Props: albedo real.
    vec3 shadeAlbedo = levelWall ? vec3(1.0) : albedo;

    vec3 result = CalcDirLight(dirLight, norm, viewDir, shadeAlbedo);

    int lightsToCount = numActivePointLights;
    if (lightsToCount > NR_POINT_LIGHTS)
        lightsToCount = NR_POINT_LIGHTS;

    // Point lights + soft-knee (evita pared final blanca)
    vec3 pointAccum = vec3(0.0);
    for (int i = 0; i < lightsToCount; i++)
        pointAccum += CalcPointLight(pointLights[i], norm, FragPos, viewDir, shadeAlbedo, isCeiling);

    {
        float pLuma = max(dot(pointAccum, vec3(0.299, 0.587, 0.114)), 0.0);
        float knee = 0.72;
        float compress = (pLuma <= knee)
            ? pLuma
            : knee + (pLuma - knee) / (1.0 + (pLuma - knee) * 2.4);
        compress = compress / (1.0 + compress * 0.55);
        float scale = (pLuma > 1e-5) ? (compress / pLuma) : 1.0;
        if (!isCeiling)
            scale *= 0.92;
        pointAccum *= scale;
    }
    result += pointAccum;

    result += CalcSpotLight(spotLight, norm, FragPos, viewDir, shadeAlbedo);

    if (levelWall)
    {
        float lightAmt = max(dot(result, vec3(0.299, 0.587, 0.114)), 0.0);
        result = albedo * lightAmt;
    }

    float distToCamera = length(viewPos - FragPos);

    // Paneles de techo: lit = fluorescentes blancos (ref img2); dark = apagados
    if (isCeiling)
    {
        float litAmount = length(result);
        float litMask = smoothstep(0.06, 0.22, litAmount);

        float luma = dot(albedo, vec3(0.299, 0.587, 0.114));
        float panelMask = smoothstep(0.50, 0.78, luma);

        float nearVis = 1.0 - smoothstep(55.0, 130.0, distToCamera);
        nearVis = nearVis * nearVis * (3.0 - 2.0 * nearVis);

        float glow = litMask * nearVis;

        // Fluorescente mas blanco/vivo en zonas lit
        result *= mix(1.0, 1.65, glow * panelMask);
        result += albedo * 0.48 * glow * panelMask;
        result += vec3(0.08, 0.075, 0.06) * glow * panelMask;

        // Dark: paneles casi negros (sin "focos fantasma")
        float darkPanel = 1.0 - glow;
        result *= mix(1.0, mix(0.22, 0.012, panelMask), darkPanel);

        float ceilExtinct = smoothstep(60.0, 140.0, distToCamera);
        result *= (1.0 - ceilExtinct * 0.92);
    }

    // Fill casi nulo: dark rooms = negro; lit solo por lámparas
    if (!isCeiling)
    {
        float fill = isFloor ? 0.0018 : 0.0012;
        result += albedo * fill;
    }

    if (levelWall)
    {
        float aL = max(dot(albedo, vec3(0.299, 0.587, 0.114)), 1e-4);
        float rL = max(dot(result, vec3(0.299, 0.587, 0.114)), 0.0);
        result = albedo * (rL / aL);
    }

    // Niebla mas temprana: pasillos se "comen" al fondo (ref img1)
    float fogStart = 42.0;
    float fogEnd = 115.0;
    float fogFactor = smoothstep(fogStart, fogEnd, distToCamera);
    result = mix(result, vec3(0.0), fogFactor);

    // Tone map por luminancia + un poco mas de contraste (lit vs sombra)
    float lumaIn = max(dot(result, vec3(0.299, 0.587, 0.114)), 1e-5);
    float mapped = (lumaIn / (lumaIn + 0.55)) * 1.18;
    mapped = pow(mapped, 0.92); // ligeramente mas contraste
    mapped = min(mapped, 0.94 + mapped * 0.05);
    result = result * (mapped / lumaIn);

    // Grade oliva suave (refs: pared/suelo/aire misma familia)
    result *= vec3(1.03, 1.00, 0.86);

    result = clamp(result, 0.0, 1.0);

    FragColor = vec4(result, 1.0);
}

vec3 CalcDirLight(DirLight light, vec3 normal, vec3 viewDir, vec3 albedo)
{
    vec3 lightDir = normalize(-light.direction);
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

    // Misma clasificacion que main() (sin gl_FrontFacing)
    bool isFloorSurf = (!isCeiling) && (normal.y > 0.55);
    bool isWall = (!isCeiling) && (!isFloorSurf);

    float diff;
    float shape = 1.0;

    if (isCeiling || normal.y < -0.35)
    {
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
        // Ref img1: caras de pared en sombra se notan varios metros.
        // N·L fuerte (lado opuesto a la luz = oscuro) + charco suave (no triángulo duro).
        float planeOff = abs(dot(toLight, normal));
        vec3 onPlane = toLight - normal * dot(toLight, normal);
        float radial = length(onPlane);

        float sigma = 4.0 + planeOff * 0.35;
        float circle = exp(-(radial * radial) / (2.0 * sigma * sigma));
        float outer = 1.0 - smoothstep(sigma * 0.7, sigma * 2.1, radial);

        shape = max(circle, outer * 0.28);
        shape = clamp(shape, 0.0, 1.0);

        // Sombra de muro: poco wrap; penumbra suave varios metros
        float facing = max(ndotl, 0.0);
        facing = smoothstep(0.02, 0.42, facing); // banda de penumbra
        facing = mix(0.06, 1.0, facing);         // lado oscuro casi negro, no gris medio
        diff = facing;
    }
    else if (isFloorSurf)
    {
        // Charcos de luz en suelo con caida a varios metros (sombras blandas de pasillo)
        float horiz = length(vec2(toLight.x, toLight.z));
        float floorCircle = exp(-(horiz * horiz) / (2.0 * 5.5 * 5.5));
        float penumbra = 1.0 - smoothstep(4.0, 14.0, horiz); // sombra blanda ~metros
        shape = max(floorCircle, penumbra * 0.35);
        float hl = max(ndotl, 0.0);
        diff = mix(0.08, 1.0, hl * hl); // suelo lejos de la normal de luz se oscurece
    }
    else
    {
        float hl = ndotl * 0.5 + 0.5;
        diff = hl * hl;
    }

    vec3 reflectDir = reflect(-lightDir, normal);
    float spec = pow(max(dot(viewDir, reflectDir), 0.0), shininess);

    float attenPhys = 1.0 / (light.constant + light.linear * distance
                           + light.quadratic * (distance * distance));
    // Caida un poco mas rapida en paredes/suelo = penumbra de varios metros (ref img1)
    float attenuation = (isWall || isFloorSurf)
        ? pow(max(attenPhys, 1e-6), 0.95)
        : attenPhys;

    float ambShape = isWall ? mix(0.12, 0.70, shape) : (isFloorSurf ? mix(0.20, 1.0, shape) : 1.0);
    float difShape = isWall ? shape : shape;

    vec3 ambient = light.ambient * albedo * attenuation * ambShape;
    vec3 diffuse = light.diffuse * diff * albedo * attenuation * difShape;
    // Specular bajo en paredes: no remarcar flechas del wallpaper
    vec3 specularValue = use_specular_map ? vec3(texture(texture_specular1, TexCoords)) : vec3(0.1);
    float specMul = isWall ? 0.06 : 1.0;
    vec3 specular = light.specular * spec * specularValue * attenuation * difShape * specMul;
    return (ambient + diffuse + specular);
}

vec3 CalcSpotLight(SpotLight light, vec3 normal, vec3 fragPos, vec3 viewDir, vec3 albedo)
{
    vec3 toFrag = fragPos - light.position;
    float distance = length(toFrag);
    if (distance < 1e-4)
        return vec3(0.0);

    vec3 spotDir = normalize(light.direction);
    vec3 rayDir = toFrag / distance;

    float theta = dot(rayDir, spotDir);
    float epsilon = light.cutOff - light.outerCutOff;
    float intensity = clamp((theta - light.outerCutOff) / max(epsilon, 1e-4), 0.0, 1.0);
    intensity = intensity * intensity;

    if (intensity <= 0.0)
        return vec3(0.0);

    vec3 lightDir = -rayDir;
    float ndotl = max(dot(normal, lightDir), 0.0);
    float diff = ndotl * 0.75 + 0.25;

    vec3 reflectDir = reflect(-lightDir, normal);
    float spec = pow(max(dot(viewDir, reflectDir), 0.0), shininess);

    float attenuation = 1.0 / (light.constant + light.linear * distance + light.quadratic * (distance * distance));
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
