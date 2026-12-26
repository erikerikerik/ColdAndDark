shader_type canvas_item;
// The scaling pixel. Lies over the whole world, so the ship, the rooms and she all share one grid.
// Zoomed out, a block covers 16 game units; every step in splits blocks in four, down to full hi-res art.
uniform sampler2D world : hint_screen_texture, repeat_disable, filter_linear;
uniform vec2 view = vec2(1280.0, 720.0);   // size of the window, in canvas units
uniform vec2 cam = vec2(0.0);              // centre of the view, in game units
uniform float zoom = 2.0;
uniform float level = 1.0;                 // log2 of the block size: 4 = 16 units, 0 = 1 unit, -2 = full detail

float hash(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }

void fragment() {
	vec2 at = cam + (SCREEN_UV - 0.5) * view / zoom;
	float fine = floor(level);
	float part = level - fine;                       // how much of the picture is still on the coarser step
	float coarse_size = exp2(fine + 1.0);
	vec2 cell = floor(at / coarse_size);
	// detail arrives from the middle of the view outwards, block by block
	float far = clamp(length((SCREEN_UV - 0.5) * vec2(1.0, view.y / view.x)) * 1.8, 0.0, 1.0);
	float turn = hash(cell) * 0.45 + (1.0 - far) * 0.55;
	float lv = turn < part ? fine + 1.0 : fine;
	float size = exp2(lv);
	if (lv <= -2.0) {
		COLOR = vec4(textureLod(world, SCREEN_UV, 0.0).rgb, 1.0);
	} else {
		vec2 corner = floor(at / size) * size;
		vec3 sum = vec3(0.0);
		vec3 best = vec3(0.0);
		float vivid = -1.0;
		for (int i = 0; i < 16; i++) {
			vec2 p = corner + (vec2(float(i % 4), float(i / 4)) + 0.5) * size / 4.0;
			vec3 c = textureLod(world, clamp((p - cam) * zoom / view + 0.5, vec2(0.001), vec2(0.999)), 0.0).rgb;
			sum += c;
			float v = max(c.r, max(c.g, c.b)) * 1.4 - min(c.r, min(c.g, c.b));
			if (v > vivid) { vivid = v; best = c; }
		}
		vec3 c = mix(sum / 16.0, best, 0.22);        // a plain average turns to mud, so lean on the strongest colour
		float retro = smoothstep(-1.0, 2.5, lv);     // the bigger the block, the fewer the colours
		vec2 id = floor(at / size);
		float dither = (mod(id.x + id.y, 2.0) - 0.5) * 0.35;
		float steps = mix(40.0, 11.0, retro);
		float grey = dot(c, vec3(0.3, 0.59, 0.11));
		c = mix(vec3(grey), c, 1.0 + 0.35 * retro);
		c = mix(c, floor(c * steps + 0.5 + dither) / steps, retro);
		COLOR = vec4(c, 1.0);
	}
}
