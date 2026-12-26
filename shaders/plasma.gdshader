shader_type canvas_item;
// The reactor column. Everything is snapped to whole pixels and five flat colours.
uniform float power = 0.0;
uniform float heat = 0.0;
uniform vec2 size = vec2(120.0, 440.0);

float hash(vec2 p) { return fract(sin(dot(p, vec2(41.3, 289.1))) * 43758.5453); }
float noise(vec2 p) {
	vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}
void fragment() {
	vec2 px = floor(UV * size * 4.0) / 4.0;
	float x = (px.x - size.x * 0.5) / (size.x * 0.5);
	float t = floor(TIME * 14.0) / 14.0;
	float sway = (noise(vec2(px.y / 46.0 - t * 1.7, t * 0.6)) - 0.5) * 0.7 * (0.4 + heat);
	float w = 0.16 + 0.42 * power + 0.2 * heat;
	float body = 1.0 - abs(x - sway * 0.6) / w;
	float n = noise(vec2(px.x / 11.0, px.y / 26.0 + t * (2.0 + 5.0 * power))) * 0.6 + noise(vec2(px.x / 5.0, px.y / 9.0 + t * 7.0)) * 0.4;
	float rings = 0.18 * power * step(0.82, fract(px.y / 74.0 + t * (0.5 + power)));
	float v = body * (0.35 + 0.95 * power) + (n - 0.5) * 0.75 * (0.3 + power) + rings;
	v = max(v, 0.10 * (0.6 + 0.4 * sin(t * 2.0)) * (1.0 - abs(x)));
	v += (mod(floor(px.x * 4.0) + floor(px.y * 4.0), 2.0) - 0.5) * 0.05;
	v += (noise(px * vec2(0.9, 0.35) + vec2(0.0, t * 22.0)) - 0.5) * 0.16 * (0.3 + power);
	vec3 dark = vec3(0.03, 0.035, 0.055);
	vec3 amber = mix(vec3(0.98, 0.52, 0.08), vec3(1.0, 0.22, 0.06), smoothstep(0.5, 0.8, heat));
	vec3 pale = mix(vec3(1.0, 0.88, 0.34), vec3(1.0, 0.52, 0.14), smoothstep(0.5, 0.8, heat));
	v = floor(v * 18.0) / 18.0;
	vec3 c = mix(dark, vec3(0.30, 0.06, 0.04), smoothstep(0.02, 0.2, v));
	c = mix(c, vec3(0.72, 0.17, 0.05), smoothstep(0.18, 0.4, v));
	c = mix(c, amber, smoothstep(0.38, 0.6, v));
	c = mix(c, pale, smoothstep(0.58, 0.8, v));
	c = mix(c, vec3(1.0, 1.0, 0.92), smoothstep(0.8, 1.05, v));
	c += step(0.80, abs(x)) * vec3(0.05, 0.07, 0.10);
	COLOR = vec4(c, 1.0);
}
