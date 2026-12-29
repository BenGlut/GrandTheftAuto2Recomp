/* Cars, people and objects keep a steady size.
 *
 * GAME.OVL computes the four corners of a sprite itself, with 14 bits of fraction (no GTE projection), then cuts each one to a whole
 * console dot. A car is two mirrored halves, so its width jumped by 2 dots as the zoom or its position moved by a hair; at 4x internal
 * resolution that is seen as a car that grows and shrinks. The three routines that write these quads are wrapped here: the original runs
 * unchanged, then the renderer is given the fraction of every corner it wrote. Guest memory, collisions and save states are untouched;
 * the fraction goes through the precision shadow the engine keeps for projected vertices, which only the drawing reads. */
#include <stdint.h>
#include <stdio.h>

#include "cpu_state.h"
#include "func_override.h"
#include "mod_plugins.h"
#include "pgxp.h"

extern uint32_t psx_read_word(uint32_t addr);
extern void gte_geometry_correction_set(int enabled);
extern int gte_geometry_correction_enabled(void);

#define NEXT_PACKET 0x80021F58u /* where the game writes its next drawing command */
#define PACKET_BYTES 0x28u      /* one textured quad: tag, then 9 words */

/* The four corners, 16 bytes apart, x then y in dots * 16384; and the two midpoints a mirrored sprite is split at. */
static int corners(uint32_t at, int32_t x[6], int32_t y[6])
{
    for (int i = 0; i < 4; i++) {
        x[i] = (int32_t)psx_read_word(at + 16u * (uint32_t)i);
        y[i] = (int32_t)psx_read_word(at + 16u * (uint32_t)i + 4u);
    }
    for (int i = 0; i < 2; i++) {
        x[4 + i] = (int32_t)(((int64_t)x[2 * i] + x[2 * i + 1]) >> 1);
        y[4 + i] = (int32_t)(((int64_t)y[2 * i] + y[2 * i + 1]) >> 1);
    }
    return 6;
}

/* A vertex word the routine wrote is one of these points cut to a whole dot (the shadow of a car also 2 dots away): give the drawing
 * the point itself. A word that matches none (a sprite cut in pieces) stays as the console has it. */
static void refine(uint32_t addr, const int32_t x[6], const int32_t y[6], int n)
{
    const uint32_t word = psx_read_word(addr);
    const int32_t wx = (int16_t)(word & 0xFFFFu), wy = (int16_t)(word >> 16);
    for (int shift = 0; shift <= 2; shift += 2) {
        for (int i = 0; i < n; i++) {
            const int32_t px = x[i] + shift * 16384, py = y[i] + shift * 16384;
            if ((px >> 14) != wx || (py >> 14) != wy) continue;
            pgxp_gte_push_sxy(px * 4, py * 4, 0, word); /* 14 bits of fraction to 16 */
            pgxp_store_gte_reg(addr, 14);
            return;
        }
    }
}

static volatile int s_off; /* for side by side films: {"cmd":"mod_cmd","name":"sprite_precision","args":"0"} */

static int switch_command(const char *args, char *reply, int cap)
{
    if (args && (args[0] == '0' || args[0] == '1')) s_off = args[0] == '0';
    snprintf(reply, (size_t)cap, "%s", s_off ? "off" : "on");
    return 0;
}

static int draw_sprite(struct CPUState *cpu)
{
    const uint32_t points = cpu->gpr[6]; /* $a2 of all three routines */
    const uint32_t first = psx_read_word(NEXT_PACKET);
    int32_t x[6], y[6];
    int n;

    func_override_call_original(cpu);

    const uint32_t next = psx_read_word(NEXT_PACKET);
    if (s_off || next <= first || next - first > 64u * PACKET_BYTES) return 1;
    if (!gte_geometry_correction_enabled()) gte_geometry_correction_set(1);
    if (!pgxp_enabled()) pgxp_set_enabled(1);
    pgxp_set_tolerance(1.0f); /* a fraction is less than one dot; the engine's 0.5 would drop half of them */
    n = corners(points, x, y);
    for (uint32_t packet = first; packet + PACKET_BYTES <= next; packet += PACKET_BYTES) {
        if ((psx_read_word(packet + 4u) >> 26) != 0x0Bu) continue; /* a textured quad: 0x2C to 0x2F */
        for (uint32_t v = 0; v < 4u; v++) refine(packet + 8u + 8u * v, x, y, n);
    }
    return 1;
}

/* Registered before the game starts; each is taken only while GAME.OVL is the code in that place (the menus' overlay shares it). */
__attribute__((constructor)) static void sprite_precision_register(void)
{
    static const struct { uint32_t addr, words[4]; } routines[] = {
        {0x80087438u, {0x27BDFFC0u, 0xAFB70034u, 0x00A0B821u, 0xAFB30024u}}, /* the shadow */
        {0x80087B8Cu, {0x27BDFFE8u, 0x00A07821u, 0x00C06821u, 0x3C0C8002u}}, /* a sprite with a second part */
        {0x80087F20u, {0x27BDFFC0u, 0x30E700FFu, 0xAFB5002Cu, 0x00A0A821u}}, /* a sprite */
    };
    (void)psx_mod_register_command("sprite_precision", switch_command);
    for (unsigned i = 0; i < sizeof routines / sizeof routines[0]; i++)
        (void)func_override_add_guarded("gta2.sprite-precision", routines[i].addr, draw_sprite, routines[i].words, 4, FO_CREDIT_SELF);
}
