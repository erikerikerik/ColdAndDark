shader_type canvas_item;
render_mode blend_add;
// Light the column throws on the hall, in dithered steps so it stays pixel art.
uniform float power = 0.0;
uniform float heat = 0.0;
uniform vec2 size = vec2(648.0, 536.0);
uniform float core_x = 205.0;

void fragment() {
	vec2 px = floor(UV * size * 2.0);
	float d = abs(px.x / 2.0 - core_x) / 430.0;
	float flick = 0.94 + 0.06 * sin(floor(TIME * 12.0) * 2.7);
	float v = clamp(1.0 - d, 0.0, 1.0);
	v = v * v * power * flick;
	float bayer = mod(px.x + 2.0 * mod(px.x + px.y, 2.0), 4.0) / 4.0;
	v = floor(v * 24.0 + bayer) / 24.0;
	COLOR = vec4(mix(vec3(0.62, 0.40, 0.12), vec3(0.70, 0.14, 0.06), clamp(heat * 1.4 - 0.5, 0.0, 1.0)) * v, 1.0);
}
