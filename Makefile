CC ?= gcc
CFLAGS := -std=c11 -Wall -Wextra -Wpedantic -Werror -O2 -Iinclude
SAN_FLAGS := -fsanitize=address,undefined -fno-omit-frame-pointer -g

SRCS := src/bms_core.c
TEST_SRCS := $(SRCS) tests/test_bms.c

.PHONY: all test san clean

all: build/test_bms

build/test_bms: $(TEST_SRCS) include/bms_types.h include/bms_core.h
	@mkdir -p build
	$(CC) $(CFLAGS) $(TEST_SRCS) -o $@

test: build/test_bms
	./build/test_bms

san: $(TEST_SRCS) include/bms_types.h include/bms_core.h
	@mkdir -p build
	$(CC) $(CFLAGS) $(SAN_FLAGS) $(TEST_SRCS) -o build/test_bms_san
	./build/test_bms_san

clean:
	rm -rf build

.PHONY: trace
trace:
	./scripts/check_traceability.sh
