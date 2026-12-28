#ifndef BMS_TYPES_H
#define BMS_TYPES_H

#include <stdbool.h>
#include <stdint.h>

#define BMS_CELL_COUNT 4U
#define BMS_DEBOUNCE_CYCLES 3U

typedef enum {
    BMS_STATE_INIT = 0,
    BMS_STATE_PRECHARGE,
    BMS_STATE_HV_ACTIVE,
    BMS_STATE_FAULT_SAFE,
    BMS_STATE_SHUTDOWN
} bms_state_t;

typedef enum {
    BMS_FAULT_NONE = 0U,
    BMS_FAULT_OPEN_WIRE = 1U << 0,
    BMS_FAULT_STUCK_HIGH = 1U << 1,
    BMS_FAULT_BOUNCE_BURST = 1U << 2,
    BMS_FAULT_OUT_OF_RANGE = 1U << 3,
    BMS_FAULT_THERMAL_HIGH = 1U << 4,
    BMS_FAULT_IMBALANCE = 1U << 5
} bms_fault_mask_t;

typedef struct {
    uint16_t cell_mv[BMS_CELL_COUNT];
    uint16_t prev_cell_mv[BMS_CELL_COUNT];
    uint8_t bounce_events[BMS_CELL_COUNT];
    int16_t temp_decideg_c;
    int32_t pack_ma;
    bool pack_telemetry_valid;
} bms_telemetry_t;

typedef struct {
    bms_state_t state;
    bool drive_requested;
    bool hv_permitted;
    uint32_t active_faults;
    uint32_t latched_faults;
    uint8_t cell_debounce[BMS_CELL_COUNT];
    uint8_t thermal_debounce;
    uint8_t imbalance_debounce;
    uint32_t step_count;
    uint16_t min_cell_mv;
    uint16_t max_cell_mv;
} bms_ctx_t;

#endif /* BMS_TYPES_H */
