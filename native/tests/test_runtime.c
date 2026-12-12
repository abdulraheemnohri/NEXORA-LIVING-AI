#include "nsee_runtime.h"
#include <assert.h>
#include <math.h>
#include <stdio.h>

static nsee_tensor tensor(float *p, uint64_t count, uint32_t rank, uint64_t d0, uint64_t d1) {
    nsee_tensor t = {0}; t.data = p; t.elements = count; t.rank = rank;
    t.dims[0] = d0; if (rank > 1) t.dims[1] = d1; return t;
}

int main(void) {
    float av[] = {1,2,3,4}, bv[] = {4,3,2,1}, outv[4] = {0};
    nsee_tensor a = tensor(av,4,2,2,2), b = tensor(bv,4,2,2,2), out = tensor(outv,4,2,2,2);
    assert(nsee_add_f32(&a,&b,&out) == NSEE_OK);
    assert(outv[0] == 5 && outv[3] == 5);
    assert(nsee_mul_f32(&a,&b,&out) == NSEE_OK);
    assert(outv[0] == 4 && outv[3] == 4);
    assert(nsee_silu_f32(&a,&out) == NSEE_OK);
    assert(outv[0] > 0.7f && outv[0] < 0.8f);
    assert(nsee_rms_norm_f32(&a,&out,2,1e-5f) == NSEE_OK);
    assert(isfinite(outv[0]) && isfinite(outv[3]));

    float ma[] = {1,2,3,4,5,6}, mb[] = {7,8,9,10,11,12}, mc[4] = {0};
    nsee_tensor ta = tensor(ma,6,2,2,3), tb = tensor(mb,6,2,3,2), tc = tensor(mc,4,2,2,2);
    assert(nsee_matmul_f32(&ta,&tb,&tc,2,3,2) == NSEE_OK);
    assert(mc[0] == 58 && mc[1] == 64 && mc[2] == 139 && mc[3] == 154);

    unsigned char arena_mem[128]; nsee_arena arena;
    assert(nsee_arena_init(&arena,arena_mem,sizeof(arena_mem)) == NSEE_OK);
    assert(nsee_arena_alloc(&arena,32,16) != 0);
    assert(nsee_arena_alloc(&arena,200,8) == 0);
    nsee_arena_reset(&arena); assert(arena.used == 0);

    {
        float qa[] = {1.0f, -2.0f, 0.5f, 3.0f};
        float qb[] = {2.0f, 1.0f, -1.0f, 4.0f};
        int8_t q8a[4], q8b[4];
        float sa = 0.0f, sb = 0.0f, qout[4] = {0};
        assert(nsee_quantize_s8(qa, q8a, 4, &sa) == NSEE_OK);
        assert(nsee_quantize_s8(qb, q8b, 4, &sb) == NSEE_OK);
        assert(q8a[3] == 127 && sa > 0.0f);
        assert(nsee_matmul_i8_f32(q8a, q8b, qout, 2, 2, 1, sa, sb) == NSEE_OK);
        assert(fabsf(qout[0] - 0.0f) < 0.15f);
        assert(fabsf(qout[1] - 10.0f) < 0.2f);
        assert(nsee_matmul_i8_f32(q8a, q8b, qout, 2, 2, 1, 0.0f, sb) == NSEE_INVALID_ARGUMENT);
    }

    a.elements = 5;
    assert(nsee_tensor_validate(&a) == NSEE_INVALID_ARGUMENT);
    puts("NSEE portable runtime tests passed");
    return 0;
}
