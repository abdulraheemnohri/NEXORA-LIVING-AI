#ifndef NSEE_BACKEND_H
#define NSEE_BACKEND_H

#include <stddef.h>
#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

#define NSEE_ABI_VERSION 1u
#define NSEE_MAX_NAME 64u
#define NSEE_MAX_DTYPE 16u

typedef enum nsee_status {
    NSEE_OK = 0,
    NSEE_UNSUPPORTED = 1,
    NSEE_INVALID_ARGUMENT = 2,
    NSEE_OUT_OF_MEMORY = 3,
    NSEE_DEVICE_LOST = 4,
    NSEE_EXECUTION_FAILED = 5
} nsee_status;

typedef enum nsee_memory_domain {
    NSEE_MEM_HOST = 0,
    NSEE_MEM_PINNED_HOST = 1,
    NSEE_MEM_DEVICE_LOCAL = 2,
    NSEE_MEM_ON_CHIP = 3,
    NSEE_MEM_STORAGE = 4
} nsee_memory_domain;

typedef struct nsee_device_info {
    uint32_t abi_version;
    char vendor[NSEE_MAX_NAME];
    char device[NSEE_MAX_NAME];
    char architecture[NSEE_MAX_NAME];
    char driver_version[NSEE_MAX_NAME];
    char firmware_version[NSEE_MAX_NAME];
    uint64_t memory_bytes;
    uint64_t on_chip_memory_bytes;
    uint64_t capability_bits;
} nsee_device_info;

typedef struct nsee_tensor_desc {
    uint32_t rank;
    uint64_t dimensions[8];
    uint64_t byte_length;
    uint32_t alignment;
    char dtype[NSEE_MAX_DTYPE];
} nsee_tensor_desc;

/*
 * Backend implementations must be fail-closed:
 * - return NSEE_UNSUPPORTED for unimplemented operations;
 * - validate all dimensions, lengths and alignments;
 * - never accept arbitrary firmware or kernel blobs from model files;
 * - do not expose vendor-private register access through this ABI.
 */
typedef struct nsee_backend_v1 {
    uint32_t abi_version;
    const char *backend_id;

    nsee_status (*probe)(nsee_device_info *out_info);
    nsee_status (*allocate)(nsee_memory_domain domain,
                            uint64_t bytes,
                            uint32_t alignment,
                            void **out_handle);
    nsee_status (*release)(void *handle);
    nsee_status (*copy)(void *dst, const void *src, uint64_t bytes);
    nsee_status (*synchronize)(void);
    nsee_status (*self_test)(uint64_t *out_test_mask);
} nsee_backend_v1;

#ifdef __cplusplus
}
#endif

#endif
