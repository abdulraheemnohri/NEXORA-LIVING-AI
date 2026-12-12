#ifndef NSEE_V3_H
#define NSEE_V3_H
#include <stddef.h>
#include <stdint.h>
#ifdef __cplusplus
extern "C" {
#endif
#define NSEE_V3_ABI 3u
#define NSEE_V3_ONCHIP_TARGET_BYTES (8u * 1024u * 1024u)
#define NSEE_V3_MAX_TOP_K 16u
typedef enum nsee_v3_status { NSEE_V3_OK=0, NSEE_V3_INVALID_ARGUMENT=1, NSEE_V3_OUT_OF_MEMORY=2, NSEE_V3_UNSUPPORTED=3, NSEE_V3_IO_ERROR=4, NSEE_V3_NUMERIC_ERROR=5 } nsee_v3_status;
typedef struct nsee_v3_moe_plan { uint32_t abi_version, hidden_size, intermediate_size, tile_size; uint64_t workspace_bytes, budget_bytes; } nsee_v3_moe_plan;
nsee_v3_status nsee_v3_moe_plan_create(uint32_t hidden_size,uint32_t intermediate_size,uint32_t requested_tile_size,uint64_t onchip_budget_bytes,nsee_v3_moe_plan *out_plan);
nsee_v3_status nsee_v3_router_topk(const float *logits,uint32_t expert_count,uint32_t top_k,uint32_t *expert_indices,float *normalized_weights);
/* state is [key_dim,value_dim], row-major. */
nsee_v3_status nsee_v3_gated_deltanet_step(const float *q,const float *k,const float *v,float decay,float beta,uint32_t key_dim,uint32_t value_dim,float *state,float *output);
typedef nsee_v3_status (*nsee_v3_storage_dma_fn)(void *context,uint64_t storage_offset,void *device_handle,uint64_t device_offset,uint64_t byte_count);
nsee_v3_status nsee_v3_stream_storage_to_device(nsee_v3_storage_dma_fn transfer,void *context,uint64_t storage_offset,void *device_handle,uint64_t device_offset,uint64_t total_bytes,uint32_t chunk_bytes,uint32_t required_alignment);
typedef struct nsee_v3_device_caps { uint32_t abi_version; uint64_t onchip_memory_bytes; uint32_t supports_matrix_engine; uint32_t supports_storage_to_device_dma; uint32_t storage_dma_alignment; } nsee_v3_device_caps;
nsee_v3_status nsee_v3_validate_device_caps(const nsee_v3_device_caps *caps);
#ifdef __cplusplus
}
#endif
#endif
