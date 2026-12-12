#include "nsee_v3.h"
#include <assert.h>
#include <math.h>
#include <stdio.h>
typedef struct probe {uint64_t calls,bytes;} probe;
static nsee_v3_status dma(void *c,uint64_t s,void *d,uint64_t t,uint64_t n){probe *p=(probe*)c;assert(s>=4096&&d&&t>=8192&&n&&n%256==0);p->calls++;p->bytes+=n;return NSEE_V3_OK;}
int main(void){
 nsee_v3_moe_plan p;uint32_t ids[2];float w[2];const float logits[4]={1,4,4,-2};float q[2]={1,.5f},k[2]={.5f,1},v[2]={2,-1},state[4]={0},out[2]={0};nsee_v3_device_caps caps={NSEE_V3_ABI,NSEE_V3_ONCHIP_TARGET_BYTES,1,1,256};probe pr={0,0};int dev=1;
 assert(nsee_v3_moe_plan_create(4096,16384,1024,NSEE_V3_ONCHIP_TARGET_BYTES,&p)==NSEE_V3_OK);assert(p.tile_size>0&&p.tile_size<p.intermediate_size&&p.workspace_bytes<=NSEE_V3_ONCHIP_TARGET_BYTES);
 assert(nsee_v3_moe_plan_create(65536,65536,4096,1024,&p)==NSEE_V3_OUT_OF_MEMORY);
 assert(nsee_v3_router_topk(logits,4,2,ids,w)==NSEE_V3_OK);assert(ids[0]==1&&ids[1]==2);assert(fabsf(w[0]+w[1]-1)<1e-6f);
 {const float bad[2]={0,NAN};assert(nsee_v3_router_topk(bad,2,1,ids,w)==NSEE_V3_NUMERIC_ERROR);}
 assert(nsee_v3_gated_deltanet_step(q,k,v,.9f,.5f,2,2,state,out)==NSEE_V3_OK);assert(isfinite(out[0])&&isfinite(out[1])&&state[0]!=0);
 assert(nsee_v3_gated_deltanet_step(q,k,v,2,.5f,2,2,state,out)==NSEE_V3_INVALID_ARGUMENT);
 assert(nsee_v3_stream_storage_to_device(dma,&pr,4096,&dev,8192,4096,1024,256)==NSEE_V3_OK);assert(pr.calls==4&&pr.bytes==4096);
 assert(nsee_v3_stream_storage_to_device(0,&pr,4096,&dev,8192,4096,1024,256)==NSEE_V3_INVALID_ARGUMENT);
 assert(nsee_v3_validate_device_caps(&caps)==NSEE_V3_OK);caps.onchip_memory_bytes=1024;assert(nsee_v3_validate_device_caps(&caps)==NSEE_V3_UNSUPPORTED);
 puts("NSEE V3 native C tests passed");return 0;
}
