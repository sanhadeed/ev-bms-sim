#include <assert.h>
#include <stdio.h>
#include "bms_core.h"

static void init_nominal_telemetry(bms_telemetry_t *t, uint16_t mv) {
    for (uint8_t i = 0U; i < BMS_CELL_COUNT; ++i) {
        t->cell_mv[i] = mv;
        t->prev_cell_mv[i] = mv;
        t->bounce_events[i] = 0U;
    }
    t->temp_decideg_c = 250;
    t->pack_ma = 0;
    t->pack_telemetry_valid = true;
}

static void step_n(bms_ctx_t *ctx, const bms_telemetry_t *t, uint32_t n) {
    for (uint32_t i = 0U; i < n; ++i) {
        bms_step(ctx, t);
    }
}

/* REQ-001 */ static void test_nominal_progression_and_shutdown(void) {
    bms_ctx_t ctx;
    bms_telemetry_t t;
    bms_init(&ctx);
    init_nominal_telemetry(&t, 3700U);
    bms_set_drive_request(&ctx, true);

    bms_step(&ctx, &t);
    assert(ctx.state == BMS_STATE_PRECHARGE);
    assert(!ctx.hv_permitted);

    bms_step(&ctx, &t);
    assert(ctx.state == BMS_STATE_HV_ACTIVE);
    assert(ctx.hv_permitted);

    bms_set_drive_request(&ctx, false);
    bms_step(&ctx, &t);
    assert(ctx.state == BMS_STATE_SHUTDOWN);
    assert(!ctx.hv_permitted);
}

/* REQ-003 */ static void test_open_wire_debounce_latch_and_clear(void) {
    bms_ctx_t ctx;
    bms_telemetry_t t;
    bms_init(&ctx);
    init_nominal_telemetry(&t, 3700U);
    bms_set_drive_request(&ctx, true);
    step_n(&ctx, &t, 2U);
    assert(ctx.state == BMS_STATE_HV_ACTIVE);

    t.cell_mv[0] = 0U;
    step_n(&ctx, &t, BMS_DEBOUNCE_CYCLES);
    assert(ctx.state == BMS_STATE_FAULT_SAFE);
    assert(!ctx.hv_permitted);
    assert((ctx.active_faults & BMS_FAULT_OPEN_WIRE) != 0U);
    assert((ctx.latched_faults & BMS_FAULT_OPEN_WIRE) != 0U);

    init_nominal_telemetry(&t, 3700U);
    bms_step(&ctx, &t);
    assert(ctx.latched_faults != BMS_FAULT_NONE);

    bms_clear_faults(&ctx, true);
    assert(ctx.latched_faults == BMS_FAULT_NONE);
    assert(ctx.state == BMS_STATE_INIT);
}

/* REQ-002 */ static void test_fault_classification_matrix(void) {
    bms_ctx_t ctx;
    bms_telemetry_t t;

    bms_init(&ctx);
    init_nominal_telemetry(&t, 3700U);
    t.bounce_events[1] = BMS_DEBOUNCE_CYCLES;
    step_n(&ctx, &t, BMS_DEBOUNCE_CYCLES);
    assert((ctx.active_faults & BMS_FAULT_BOUNCE_BURST) != 0U);

    bms_init(&ctx);
    init_nominal_telemetry(&t, 4210U);
    t.prev_cell_mv[2] = 4210U;
    step_n(&ctx, &t, BMS_DEBOUNCE_CYCLES);
    assert((ctx.active_faults & BMS_FAULT_STUCK_HIGH) != 0U);

    bms_init(&ctx);
    init_nominal_telemetry(&t, 3700U);
    t.cell_mv[3] = 4600U;
    step_n(&ctx, &t, BMS_DEBOUNCE_CYCLES);
    assert((ctx.active_faults & BMS_FAULT_OUT_OF_RANGE) != 0U);

    bms_init(&ctx);
    init_nominal_telemetry(&t, 3700U);
    t.temp_decideg_c = 650;
    step_n(&ctx, &t, BMS_DEBOUNCE_CYCLES);
    assert((ctx.active_faults & BMS_FAULT_THERMAL_HIGH) != 0U);
}

int main(void) {
    test_nominal_progression_and_shutdown();
    test_open_wire_debounce_latch_and_clear();
    test_fault_classification_matrix();
    printf("ALL HIGH-LEVEL C BMS TESTS PASSED\n");
    return 0;
}
