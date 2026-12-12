#ifndef NSEE_SAFETENSORS_H
#define NSEE_SAFETENSORS_H

#include <stddef.h>
#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

#define NSEE_ST_MAX_NAME 128u
#define NSEE_ST_MAX_RANK 8u
#define NSEE_ST_MAX_HEADER (16u * 1024u * 1024u)

typedef enum nsee_st_dtype {
    NSEE_ST_F16, NSEE_ST_BF16, NSEE_ST_F32, NSEE_ST_F64,
    NSEE_ST_I8, NSEE_ST_U8, NSEE_ST_I16, NSEE_ST_I32, NSEE_ST_I64, NSEE_ST_BOOL
} nsee_st_dtype;

typedef struct nsee_st_tensor {
    char name[NSEE_ST_MAX_NAME];
    nsee_st_dtype dtype;
    uint32_t rank;
    uint64_t shape[NSEE_ST_MAX_RANK];
    uint64_t data_begin;
    uint64_t data_end;
} nsee_st_tensor;

/* Parses the JSON header only. data_size is the byte length after the header.
 * entries is caller-owned storage; no heap allocation or model code execution occurs.
 */
int nsee_safetensors_parse(const uint8_t *header, size_t header_size,
                           uint64_t data_size, nsee_st_tensor *entries,
                           size_t entry_capacity, size_t *entry_count);

#ifdef __cplusplus
}
#endif
#endif
