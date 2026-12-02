/* Every route is playable in both directions, with independent geometry. */
#include "pt_test.h"
#include "pleb_tower.h"

#include <math.h>
#include <string.h>

static void test_endless_and_refits(void)
{
    pt_game game;
    pt_game_init_map(&game, 2u, 0u, 42u);
    game.headless = true;
    game.endless = true;
    const pt_campaign_def *operation = pt_game_campaign(&game);
    game.wave.index = (uint16_t)(operation->wave_count - 1u);
    game.wave.total = game.wave.spawned = 1u;
    game.phase = PT_PHASE_WAVE;
    game.cleared_waves = game.wave.index;
    pt_game_step(&game, PT_STEP_SECONDS);
    PT_CHECK_EQ_INT(game.phase, PT_PHASE_BUILD);
    PT_CHECK_EQ_INT(game.cleared_waves, operation->wave_count);
    PT_CHECK_EQ_INT(game.wave.index, operation->wave_count - 4);
    PT_CHECK_EQ_INT(game.units.health_percent, 140);
    pt_unit *unit = pt_units_spawn(&game.units, 0u, 1.0f, 4.0f);
    PT_CHECK(unit && unit->integrity_max == 105 && unit->integrity == 105,
             "the next tide spawns stronger units");

    for (uint16_t kind = 0u; kind < 2u; ++kind) {
        uint8_t pad = (uint8_t)(kind + 1u);
        game.economy.currency = 2000;
        PT_CHECK(pt_fixture_place(&game, pad, kind), "place a refit candidate");
        pt_fixture *fixture = pt_fixture_at_pad(&game, pad);
        const pt_fixture_def *definition = pt_fixture_def_at(game.campaign, kind);
        game.economy.currency = 0;
        PT_CHECK(!pt_fixture_refit(&game, pad) && fixture && !fixture->refit,
                 "failed refit leaves the original tower intact");
        game.economy.currency = 2000;
        PT_CHECK(pt_fixture_refit(&game, pad), "buy a specialization");
        PT_CHECK(!pt_fixture_refit(&game, pad), "a refit is a single branch choice");
        PT_CHECK_EQ_INT(game.economy.currency, 2000 - (int)definition->tiers[1].cost);
        pt_tier_def weapon = pt_fixture_stats(definition, fixture, 1u);
        PT_CHECK(weapon.splash_radius > 0.0f && weapon.targets ==
            (kind == 0u ? PT_TARGETS_GROUND : PT_TARGETS_AIR), "branch has its own targets and area");
        PT_CHECK(pt_fixture_upgrade(&game, pad) && fixture->refit && fixture->tier == 2u,
                 "final upgrade retains the chosen weapon");
    }

    pt_game_start_demo(&game);
    for (unsigned i = 0u; i < 7u * PT_TICK_HZ; ++i) pt_game_step(&game, PT_STEP_SECONDS);
    PT_CHECK(game.demo && game.units.live > 0u, "idle display runs the shipping simulation");
    pt_renderer renderer;
    PT_CHECK(pt_render_init(&renderer, PT_LOGICAL_WIDTH, PT_LOGICAL_HEIGHT), "initialize demo capture");
    if (renderer.soft) {
        pt_render_frame(&renderer, &game, 0.0);
        PT_CHECK(pt_render_write_ppm(&renderer, "build/silt-lock-demo.ppm"), "capture the demo");
        pt_render_shutdown(&renderer);
    }
}

void pt_test_maps(void)
{
    test_endless_and_refits();
    PT_CHECK_EQ_INT(PT_MAP_COUNT, 4);
    PT_CHECK(strcmp(pt_map(1u)->id, "rail-yard") == 0, "stable Rail Yard map id");
    PT_CHECK_EQ_INT(pt_map(1u)->pad_count, 20);
    PT_CHECK(pt_map_pad(1u, 21u) == NULL, "unused capacity is not a build pad");
    for (uint8_t map = 0u; map < PT_MAP_COUNT; ++map) {
        for (uint8_t campaign = 0u; campaign < PT_CAMPAIGN_COUNT; ++campaign) {
            pt_game game;
            pt_game_init_map(&game, map, campaign, 123u);
            game.headless = true;
            const pt_campaign_def *operation = pt_game_campaign(&game);
            PT_CHECK_EQ_INT(game.board.map, map);
            PT_CHECK_EQ_INT(game.board.spawn_cell,
                            pt_cell_index(operation->spawn_x, operation->spawn_y));
            unsigned int pads = 0u, lane = 0u;
            for (size_t cell = 0u; cell < PT_CELL_COUNT; ++cell) {
                if (game.board.pad_index[cell]) ++pads;
                if (game.board.lane[cell]) {
                    ++lane;
                    PT_CHECK(!game.board.pad_index[cell], "road never crosses a build pad");
                    PT_CHECK(game.board.distance[cell] != PT_DISTANCE_UNREACHABLE,
                              "every road cell reaches the goal");
                }
            }
            PT_CHECK_EQ_INT(pads, pt_map(map)->pad_count);
            PT_CHECK_EQ_INT(lane, map == 0u ? 51 : map == 1u ? 61 : map == 2u ? 68 : 40);

            /* Walk an actual enemy along every bend, including the reverse route. */
            pt_unit *unit = pt_units_spawn(&game.units, 0u,
                (float)operation->spawn_x + 0.5f, (float)operation->spawn_y + 0.5f);
            PT_CHECK(unit != NULL, "spawn route probe");
            if (!unit) continue;
            float farthest = 0.0f;
            for (unsigned int tick = 0u; unit->alive && tick < 18000u; ++tick) {
                pt_units_update(&game, PT_STEP_SECONDS);
                float nearest = 10000.0f;
                for (unsigned int cell = 0u; cell < PT_CELL_COUNT; ++cell) {
                    if (!game.board.lane[cell]) continue;
                    float x = (float)(cell % PT_COLUMNS) + 0.5f;
                    float y = (float)(cell / PT_COLUMNS) + 0.5f;
                    float dx = (float)game.board.flow_x[cell];
                    float dy = (float)game.board.flow_y[cell];
                    float t = fminf(1.0f, fmaxf(0.0f,
                        (unit->x - x) * dx + (unit->y - y) * dy));
                    float offset_x = unit->x - x - t * dx;
                    float offset_y = unit->y - y - t * dy;
                    nearest = fminf(nearest, offset_x * offset_x + offset_y * offset_y);
                }
                farthest = fmaxf(farthest, sqrtf(nearest));
            }
            /* Interpolated flow rounds the inside of bends. Allow the curb,
             * while proving the enemy never takes a shortcut across scenery. */
            PT_CHECK(farthest <= 0.65f, "map %u campaign %u: road deviation %.3f cells",
                      map, campaign, farthest);
            PT_CHECK(!unit->alive, "ground enemy reaches the selected goal");
            PT_CHECK_EQ_INT(game.economy.integrity,
                operation->starting_integrity - operation->units[0].mass);

            /* Air uses that map's endpoints, while still flying directly. */
            uint16_t air = 0u;
            while (air < operation->unit_count && !operation->units[air].air) ++air;
            PT_CHECK(air < operation->unit_count, "campaign has an air route");
            unit = pt_units_spawn(&game.units, air,
                (float)operation->spawn_x + 0.5f, (float)operation->spawn_y + 0.5f);
            PT_CHECK(unit != NULL, "spawn air route probe");
            if (!unit) continue;
            for (unsigned int tick = 0u; unit->alive && tick < 18000u; ++tick)
                pt_units_update(&game, PT_STEP_SECONDS);
            PT_CHECK(!unit->alive, "air reaches selected map's goal");
            PT_CHECK_EQ_INT(game.economy.integrity,
                operation->starting_integrity - operation->units[0].mass - operation->units[air].mass);
        }
    }
    pt_game game;
    pt_game_init_map(&game, 1u, 0u, 456u);
    game.headless = true;
    PT_CHECK(!pt_fixture_place(&game, 21u, 0u), "Rail Yard rejects Maple-only pad ids");
    PT_CHECK(pt_fixture_place(&game, 6u, 0u), "place gun at loading-yard bend");
    pt_unit *target = pt_units_spawn(&game.units, 0u, 24.5f, 10.5f);
    PT_CHECK(target != NULL, "spawn in Rail Yard gun range");
    pt_fixtures_update(&game, PT_STEP_SECONDS);
    PT_CHECK(game.projectiles.live > 0u, "gun fires from selected map's pad coordinates");
    for (unsigned int tick = 0u; tick < 120u && target && target->alive; ++tick)
        pt_combat_update(&game, PT_STEP_SECONDS);
    PT_CHECK(target && target->integrity < pt_unit_def_at(0u, 0u)->integrity,
              "projectile hits enemy on Rail Yard road");
    PT_CHECK_EQ_INT(pt_game_wave(&game, 0u)->total_units, 8);
    PT_CHECK(pt_game_wave(&game, 0u)->interval > pt_wave_def_at(0u, 0u)->interval,
              "Rail Yard uses its separately tuned opening");
}
