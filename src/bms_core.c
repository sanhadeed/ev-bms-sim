/* REQ-001 REQ-002 REQ-003: High-level state machine, debounced faults, latching */
#include "bms_core.h"

#define CELL_MIN_MV 2500U
#define CELL_MAX_MV 4250U
#define CELL_STUCK_HIGH_MV 4200U
#define CELL_MAX_IMBALANCE_MV 250U
#define TEMP_MAX_DECIDEG_C 600 /* 60.0 C */

static bool drive_requested = false;

void bms_init(bms_ctx_t *ctx) {
    if (!ctx) {
        return;
    }
    ctx->state = BMS_STATE_INIT;
    ctx->hv_permitted = false;
    ctx->active_faults = BMS_FAULT_NONE;
    ctx->latched_faults = BMS_FAULT_NONE;
    ctx->thermal_debounce = 0U;
    ctx->imbalance_debounce = 0U;
    ctx->step_count = 0U;
    ctx->min_cell_mv = 0U;
    ctx->max_cell_mv = 0U;
    for (uint8_t i = 0U; i < BMS_CELL_COUNT; ++i) {
        ctx->cell_debounce[i] = 0U;
    }
    drive_requested = false;
}

void bms_set_drive_request(bms_ctx_t *ctx, bool enable_hv) {
    if (!ctx) {
        return;
    }
    drive_requested = enable_hv;
}

void bms_clear_faults(bms_ctx_t *ctx, bool conditions_nominal) {
    if (!ctx) {
        return;
    }
    if (conditions_nominal && ctx->active_faults == BMS_FAULT_NONE) {
        ctx->latched_faults = BMS_FAULT_NONE;
        if (ctx->state == BMS_STATE_FAULT_SAFE) {
            ctx->state = BMS_STATE_INIT;
        }
    }
}

static uint32_t classify_cell_faults(const bms_telemetry_t *t, uint8_t idx) {
    uint16_t mv = t->cell_mv[idx];
    uint16_t prev = t->prev_cell_mv[idx];
    uint32_t faults = BMS_FAULT_NONE;

    if (mv == 0U) {
        faults |= BMS_FAULT_OPEN_WIRE;
    }
    if (mv != 0U && (mv < CELL_MIN_MV || mv > CELL_MAX_MV)) {
        faults |= BMS_FAULT_OUT_OF_RANGE;
    }
    if (t->bounce_events[idx] >= BMS_DEBOUNCE_CYCLES) {
        faults |= BMS_FAULT_BOUNCE_BURST;
    }
    if (mv >= CELL_STUCK_HIGH_MV && mv == prev && t->pack_ma <= 0) {
        faults |= BMS_FAULT_STUCK_HIGH;
    }
    return faults;
}

void bms_step(bms_ctx_t *ctx, const bms_telemetry_t *t) {
    if (!ctx || !t) {
        return;
    }

    ctx->step_count += 1U;
    uint32_t detected = BMS_FAULT_NONE;
    uint16_t min_v = UINT16_MAX;
    uint16_t max_v = 0U;

    for (uint8_t i = 0U; i < BMS_CELL_COUNT; ++i) {
        uint16_t v = t->cell_mv[i];
        if (v < min_v) {
            min_v = v;
        }
        if (v > max_v) {
            max_v = v;
        }

        uint32_t cell_faults = classify_cell_faults(t, i);
        if (cell_faults != BMS_FAULT_NONE) {
            if (ctx->cell_debounce[i] < BMS_DEBOUNCE_CYCLES) {
                ctx->cell_debounce[i] += 1U;
            }
            if (ctx->cell_debounce[i] >= BMS_DEBOUNCE_CYCLES) {
                detected |= cell_faults;
            }
        } else if (ctx->cell_debounce[i] > 0U) {
            ctx->cell_debounce[i] -= 1U;
        }
    }

    ctx->min_cell_mv = min_v;
    ctx->max_cell_mv = max_v;

    if (t->temp_decideg_c > TEMP_MAX_DECIDEG_C) {
        if (ctx->thermal_debounce < BMS_DEBOUNCE_CYCLES) {
            ctx->thermal_debounce += 1U;
        }
        if (ctx->thermal_debounce >= BMS_DEBOUNCE_CYCLES) {
            detected |= BMS_FAULT_THERMAL_HIGH;
        }
    } else if (ctx->thermal_debounce > 0U) {
        ctx->thermal_debounce -= 1U;
    }

    if ((uint32_t)(max_v - min_v) > CELL_MAX_IMBALANCE_MV || !t->pack_telemetry_valid) {
        if (ctx->imbalance_debounce < BMS_DEBOUNCE_CYCLES) {
            ctx->imbalance_debounce += 1U;
        }
        if (ctx->imbalance_debounce >= BMS_DEBOUNCE_CYCLES) {
            detected |= BMS_FAULT_IMBALANCE;
        }
    } else if (ctx->imbalance_debounce > 0U) {
        ctx->imbalance_debounce -= 1U;
    }

    ctx->active_faults = detected;
    ctx->latched_faults |= detected;

    if (ctx->active_faults != BMS_FAULT_NONE) {
        ctx->state = BMS_STATE_FAULT_SAFE;
        ctx->hv_permitted = false;
        return;
    }

    switch (ctx->state) {
        case BMS_STATE_INIT:
            ctx->hv_permitted = false;
            if (drive_requested) {
                ctx->state = BMS_STATE_PRECHARGE;
            }
            break;
        case BMS_STATE_PRECHARGE:
            ctx->hv_permitted = false;
            if (!drive_requested) {
                ctx->state = BMS_STATE_SHUTDOWN;
            } else if (ctx->step_count >= 2U) {
                ctx->state = BMS_STATE_HV_ACTIVE;
                ctx->hv_permitted = true;
            }
            break;
        case BMS_STATE_HV_ACTIVE:
            ctx->hv_permitted = drive_requested;
            if (!drive_requested) {
                ctx->state = BMS_STATE_SHUTDOWN;
                ctx->hv_permitted = false;
            }
            break;
        case BMS_STATE_FAULT_SAFE:
            ctx->hv_permitted = false;
            break;
        case BMS_STATE_SHUTDOWN:
            ctx->hv_permitted = false;
            if (drive_requested) {
                ctx->state = BMS_STATE_INIT;
            }
            break;
    }
}
