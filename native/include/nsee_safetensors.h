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

/* Reads exactly length bytes at offset. Implementations may use files, UFS,
 * flash, or another bounded random-access source. No whole-file mapping required.
 */
typedef int (*nsee_st_read_at_fn)(void *context, uint64_t offset,
                                  void *destination, size_t length);

typedef struct nsee_st_file {
    uint64_t file_size;
    uint64_t data_offset;
    uint64_t data_size;
    size_t tensor_count;
} nsee_st_file;

/* Parses the JSON header only. data_size is the byte length after the header.
 * entries is caller-owned storage; no heap allocation or model code execution occurs.
 */
int nsee_safetensors_parse(const uint8_t *header, size_t header_size,
                           uint64_t data_size, nsee_st_tensor *entries,
                           size_t entry_capacity, size_t *entry_count);

/* Reads the standard 8-byte little-endian header-length prefix and bounded JSON
 * header. header_buffer and entries are caller-owned. The file payload is not read.
 */
int nsee_safetensors_read_header(nsee_st_read_at_fn read_at, void *context,
                                 uint64_t file_size, uint8_t *header_buffer,
                                 size_t header_capacity,
                                 nsee_st_tensor *entries, size_t entry_capacity,
                                 nsee_st_file *file_info);

/* Reads one bounded slice from a tensor payload. relative_offset is relative to
 * the tensor start; destination memory is caller-owned and length is caller-bounded.
 */
int nsee_safetensors_read_tensor_range(nsee_st_read_at_fn read_at, void *context,
                                       const nsee_st_file *file_info,
                                       const nsee_st_tensor *tensor,
                                       uint64_t relative_offset,
                                       void *destination, size_t length);

#ifdef __cplusplus
}
#endif
#endif
