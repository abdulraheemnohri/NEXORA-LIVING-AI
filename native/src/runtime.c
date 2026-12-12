#include "nsee_runtime.h"
#include <stdint.h>
#include <math.h>
#include <limits.h>

static int shape_equal(const nsee_tensor *a, const nsee_tensor *b) {
    uint32_t i;
    if (a->rank != b->rank || a->elements != b->elements) return 0;
    for (i = 0; i < a->rank; ++i) if (a->dims[i] != b->dims[i]) return 0;
    return 1;
}

nsee_status nsee_tensor_validate(const nsee_tensor *t) {
    uint64_t count = 1;
    uint32_t i;
    if (!t || !t->data || t->rank == 0 || t->rank > 4 || t->elements == 0) return NSEE_INVALID_ARGUMENT;
    for (i = 0; i < t->rank; ++i) {
        if (t->dims[i] == 0 || count > UINT64_MAX / t->dims[i]) return NSEE_INVALID_ARGUMENT;
        count *= t->dims[i];
    }
    return count == t->elements ? NSEE_OK : NSEE_INVALID_ARGUMENT;
}

nsee_status nsee_arena_init(nsee_arena *a, void *memory, size_t capacity) {
    if (!a || (!memory && capacity) || capacity == 0) return NSEE_INVALID_ARGUMENT;
    a->memory = (uint8_t *)memory; a->capacity = capacity; a->used = 0;
    return NSEE_OK;
}

void *nsee_arena_alloc(nsee_arena *a, size_t bytes, size_t alignment) {
    size_t start, remainder, padding;
    if (!a || !a->memory || bytes == 0 || alignment == 0 || (alignment & (alignment - 1)) != 0) return 0;
    remainder = (size_t)((uintptr_t)(a->memory + a->used) & (alignment - 1));
    padding = remainder ? alignment - remainder : 0;
    if (a->used > a->capacity || padding > a->capacity - a->used) return 0;
    start = a->used + padding;
    if (bytes > a->capacity - start) return 0;
    a->used = start + bytes;
    return a->memory + start;
}

void nsee_arena_reset(nsee_arena *a) { if (a) a->used = 0; }

nsee_status nsee_add_f32(const nsee_tensor *a, const nsee_tensor *b, nsee_tensor *out) {
    uint64_t i;
    if (nsee_tensor_validate(a) || nsee_tensor_validate(b) || nsee_tensor_validate(out) ||
        !shape_equal(a, b) || !shape_equal(a, out)) return NSEE_INVALID_ARGUMENT;
    for (i = 0; i < a->elements; ++i) out->data[i] = a->data[i] + b->data[i];
    return NSEE_OK;
}

nsee_status nsee_mul_f32(const nsee_tensor *a, const nsee_tensor *b, nsee_tensor *out) {
    uint64_t i;
    if (nsee_tensor_validate(a) || nsee_tensor_validate(b) || nsee_tensor_validate(out) ||
        !shape_equal(a, b) || !shape_equal(a, out)) return NSEE_INVALID_ARGUMENT;
    for (i = 0; i < a->elements; ++i) out->data[i] = a->data[i] * b->data[i];
    return NSEE_OK;
}

nsee_status nsee_silu_f32(const nsee_tensor *in, nsee_tensor *out) {
    uint64_t i;
    if (nsee_tensor_validate(in) || nsee_tensor_validate(out) || !shape_equal(in, out)) return NSEE_INVALID_ARGUMENT;
    for (i = 0; i < in->elements; ++i) {
        float x = in->data[i];
        float sigmoid = 1.0f / (1.0f + __builtin_expf(-x));
        out->data[i] = x * sigmoid;
    }
    return NSEE_OK;
}

nsee_status nsee_rms_norm_f32(const nsee_tensor *in, nsee_tensor *out,
                              uint64_t width, float epsilon) {
    uint64_t row, col;
    if (nsee_tensor_validate(in) || nsee_tensor_validate(out) || !shape_equal(in, out) ||
        width == 0 || in->elements % width != 0 || epsilon <= 0.0f) return NSEE_INVALID_ARGUMENT;
    for (row = 0; row < in->elements / width; ++row) {
        double sum = 0.0;
        float inv;
        for (col = 0; col < width; ++col) {
            float x = in->data[row * width + col]; sum += (double)x * (double)x;
        }
        inv = 1.0f / __builtin_sqrtf((float)(sum / (double)width) + epsilon);
        for (col = 0; col < width; ++col) out->data[row * width + col] = in->data[row * width + col] * inv;
    }
    return NSEE_OK;
}

nsee_status nsee_matmul_f32(const nsee_tensor *a, const nsee_tensor *b,
                            nsee_tensor *out, uint64_t m, uint64_t k, uint64_t n) {
    uint64_t i, j, p;
    if (nsee_tensor_validate(a) || nsee_tensor_validate(b) || nsee_tensor_validate(out) ||
        !m || !k || !n || a->elements != m * k || b->elements != k * n || out->elements != m * n)
        return NSEE_INVALID_ARGUMENT;
    for (i = 0; i < m; ++i) for (j = 0; j < n; ++j) {
        float sum = 0.0f;
        for (p = 0; p < k; ++p) sum += a->data[i * k + p] * b->data[p * n + j];
        out->data[i * n + j] = sum;
    }
    return NSEE_OK;
}

nsee_status nsee_quantize_s8(const float *input, int8_t *output,
                             uint64_t elements, float *scale) {
    uint64_t i;
    float max_abs = 0.0f;
    if (!input || !output || !scale || elements == 0) return NSEE_INVALID_ARGUMENT;
    for (i = 0; i < elements; ++i) {
        float value = input[i];
        if (!isfinite(value)) return NSEE_INVALID_ARGUMENT;
        if (fabsf(value) > max_abs) max_abs = fabsf(value);
    }
    *scale = max_abs > 0.0f ? max_abs / 127.0f : 1.0f;
    for (i = 0; i < elements; ++i) {
        long q = lroundf(input[i] / *scale);
        if (q > 127) q = 127;
        if (q < -127) q = -127;
        output[i] = (int8_t)q;
    }
    return NSEE_OK;
}

nsee_status nsee_matmul_i8_f32(const int8_t *a, const int8_t *b, float *out,
                               uint64_t m, uint64_t k, uint64_t n,
                               float scale_a, float scale_b) {
    uint64_t i, j, p;
    float output_scale = scale_a * scale_b;
    if (!a || !b || !out || m == 0 || k == 0 || n == 0 ||
        m > UINT64_MAX / k || k > UINT64_MAX / n ||
        m > UINT64_MAX / n || k > (uint64_t)(INT64_MAX / 16129) ||
        !isfinite(scale_a) || !isfinite(scale_b) || !isfinite(output_scale) ||
        scale_a <= 0.0f || scale_b <= 0.0f) return NSEE_INVALID_ARGUMENT;
    for (i = 0; i < m; ++i) {
        for (j = 0; j < n; ++j) {
            int64_t accumulator = 0;
            for (p = 0; p < k; ++p)
                accumulator += (int32_t)a[i * k + p] * (int32_t)b[p * n + j];
            out[i * n + j] = (float)accumulator * output_scale;
        }
    }
    return NSEE_OK;
}
