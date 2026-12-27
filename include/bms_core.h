#ifndef BMS_CORE_H
#define BMS_CORE_H

#include "bms_types.h"

void bms_init(bms_ctx_t *ctx);
void bms_set_drive_request(bms_ctx_t *ctx, bool enable_hv);
void bms_clear_faults(bms_ctx_t *ctx, bool conditions_nominal);
void bms_step(bms_ctx_t *ctx, const bms_telemetry_t *telemetry);

#endif /* BMS_CORE_H */
