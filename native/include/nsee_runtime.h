#ifndef NSEE_RUNTIME_H
#define NSEE_RUNTIME_H

#include "nsee_backend.h"

#ifdef __cplusplus
extern "C" {
#endif

#define NSEE_RUNTIME_ABI 1u

typedef struct nsee_tensor {
    float *data;
    uint64_t elements;
    uint32_t rank;
    uint64_t dims[4];
} nsee_tensor;

typedef struct nsee_arena {
    uint8_t *memory;
    size_t capacity;
    size_t used;
} nsee_arena;

nsee_status nsee_tensor_validate(const nsee_tensor *tensor);
nsee_status nsee_arena_init(nsee_arena *arena, void *memory, size_t capacity);
void *nsee_arena_alloc(nsee_arena *arena, size_t bytes, size_t alignment);
void nsee_arena_reset(nsee_arena *arena);

nsee_status nsee_add_f32(const nsee_tensor *a, const nsee_tensor *b, nsee_tensor *out);
nsee_status nsee_mul_f32(const nsee_tensor *a, const nsee_tensor *b, nsee_tensor *out);
nsee_status nsee_silu_f32(const nsee_tensor *input, nsee_tensor *out);
nsee_status nsee_rms_norm_f32(const nsee_tensor *input, nsee_tensor *out,
                              uint64_t width, float epsilon);
nsee_status nsee_matmul_f32(const nsee_tensor *a, const nsee_tensor *b,
                            nsee_tensor *out, uint64_t m, uint64_t k, uint64_t n);

#ifdef __cplusplus
}
#endif
#endif
