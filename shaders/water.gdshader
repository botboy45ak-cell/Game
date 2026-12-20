shader_type spatial;
render_mode blend_mix, depth_draw_opaque, cull_back, diffuse_burley, specular_schlick_ggx;

// Still lake water: slow ripples in the vertex, fine noise in the colour and a
// shallow-angle sheen so the far water takes the sky's colour instead of a mirror.

uniform vec3 deep_color : source_color = vec3(0.02, 0.07, 0.10);
uniform vec3 shallow_color : source_color = vec3(0.05, 0.14, 0.17);
uniform vec3 sheen_color : source_color = vec3(0.52, 0.58, 0.66);
uniform float ripple = 0.04;
uniform float sheen = 0.28;

varying vec3 world_pos;

float hash(vec2 p) {
	return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}

float noise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	float a = hash(i);
	float b = hash(i + vec2(1.0, 0.0));
	float c = hash(i + vec2(0.0, 1.0));
	float d = hash(i + vec2(1.0, 1.0));
	return mix(mix(a, b, f.x), mix(c, d, f.x), f.y);
}

void vertex() {
	world_pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	VERTEX.y += sin(world_pos.x * 0.30 + TIME * 0.55) * ripple;
	VERTEX.y += sin(world_pos.z * 0.24 - TIME * 0.42) * ripple;
}

void fragment() {
	vec2 uv = world_pos.xz * 0.55;
	float n1 = noise(uv + vec2(TIME * 0.10, 0.0));
	float n2 = noise(uv * 3.1 - vec2(0.0, TIME * 0.12));
	float w = n1 * 0.6 + n2 * 0.4;

	float facing = clamp(dot(normalize(NORMAL), normalize(VIEW)), 0.0, 1.0);
	float fres = pow(1.0 - facing, 2.5);

	ALBEDO = mix(deep_color, shallow_color, w * 0.55);
	ROUGHNESS = mix(0.14, 0.26, w);
	METALLIC = 0.0;
	SPECULAR = 0.22;
	EMISSION = sheen_color * fres * sheen;

	vec3 tilt = vec3((n1 - 0.5) * 0.16, 0.0, (n2 - 0.5) * 0.16);
	NORMAL = normalize(NORMAL + tilt);
}
