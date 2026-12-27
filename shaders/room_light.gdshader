shader_type canvas_item;
// How much of a room you can see: the light its power gives, plus her headlamp if she is in it.
uniform vec3 tint = vec3(1.0);
uniform vec2 her = vec2(0.0);      // where her lamp is, in game units
uniform float facing = 1.0;
uniform float lamp = 0.0;          // 0 unless she is in this room
varying vec2 at;

void vertex() { at = VERTEX; }

void fragment() {
	vec3 art = COLOR.rgb;                    // texture times draw colour, so plain rectangles keep theirs
	vec2 to = at - her;
	float d = length(to);
	float ahead = dot(to / max(d, 0.01), normalize(vec2(facing, 0.12)));
	float beam = smoothstep(0.80, 0.97, ahead) * smoothstep(260.0, 20.0, d);
	float halo = smoothstep(74.0, 0.0, d) * 0.55;
	COLOR = vec4(art * (tint + vec3(1.0, 0.93, 0.78) * max(beam, halo) * lamp), 1.0);
}
