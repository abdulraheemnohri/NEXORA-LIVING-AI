#include "nsee_v3.h"
#include <math.h>
#include <limits.h>
#include <string.h>
static int add_u64(uint64_t a,uint64_t b,uint64_t *o){if(a>UINT64_MAX-b)return 0;*o=a+b;return 1;}
static int mul_u64(uint64_t a,uint64_t b,uint64_t *o){if(b&&a>UINT64_MAX/b)return 0;*o=a*b;return 1;}
static int align_u64(uint64_t v,uint64_t a,uint64_t *o){uint64_t r;if(!a)return 0;r=v%a;return r?add_u64(v,a-r,o):(*o=v,1);}
nsee_v3_status nsee_v3_moe_plan_create(uint32_t h,uint32_t inter,uint32_t requested,uint64_t budget,nsee_v3_moe_plan *out){
 uint64_t hb,tb,raw,aligned;uint32_t tile;
 if(!out||!h||!inter||!requested||!budget)return NSEE_V3_INVALID_ARGUMENT;
 tile=requested<inter?requested:inter;
 if(!mul_u64(h,sizeof(float),&hb))return NSEE_V3_INVALID_ARGUMENT;
 for(;;){
  if(!mul_u64(h,tile,&raw)||!mul_u64(raw,sizeof(float),&raw)||!mul_u64(raw,2,&raw)||
     !mul_u64(tile,sizeof(float)*2u,&tb)||!add_u64(raw,tb,&raw)||!add_u64(raw,hb,&raw)||!align_u64(raw,128,&aligned))return NSEE_V3_INVALID_ARGUMENT;
  if(aligned<=budget)break;
  if(tile==1)return NSEE_V3_OUT_OF_MEMORY;
  tile/=2;if(!tile)tile=1;
 }
 memset(out,0,sizeof(*out));out->abi_version=NSEE_V3_ABI;out->hidden_size=h;out->intermediate_size=inter;out->tile_size=tile;out->workspace_bytes=aligned;out->budget_bytes=budget;return NSEE_V3_OK;
}
nsee_v3_status nsee_v3_router_topk(const float *logits,uint32_t count,uint32_t topk,uint32_t *ids,float *weights){
 uint32_t i,j;double maxv=-INFINITY,sum=0;
 if(!logits||!ids||!weights||!count||!topk||topk>count||topk>NSEE_V3_MAX_TOP_K)return NSEE_V3_INVALID_ARGUMENT;
 for(i=0;i<count;i++)if(!isfinite(logits[i]))return NSEE_V3_NUMERIC_ERROR;
 for(i=0;i<topk;i++){uint32_t best=UINT32_MAX;for(j=0;j<count;j++){uint32_t p,used=0;for(p=0;p<i;p++)if(ids[p]==j){used=1;break;}if(!used&&(best==UINT32_MAX||logits[j]>logits[best]||(logits[j]==logits[best]&&j<best)))best=j;}if(best==UINT32_MAX)return NSEE_V3_NUMERIC_ERROR;ids[i]=best;if(logits[best]>maxv)maxv=logits[best];}
 for(i=0;i<topk;i++){weights[i]=(float)exp((double)logits[ids[i]]-maxv);sum+=weights[i];}
 if(!(sum>0)||!isfinite(sum))return NSEE_V3_NUMERIC_ERROR;
 for(i=0;i<topk;i++) { weights[i]=(float)(weights[i]/sum); }
 return NSEE_V3_OK;
}
nsee_v3_status nsee_v3_gated_deltanet_step(const float *q,const float *k,const float *v,float decay,float beta,uint32_t kd,uint32_t vd,float *state,float *out){
 uint32_t i,j;if(!q||!k||!v||!state||!out||!kd||!vd||!isfinite(decay)||!isfinite(beta)||decay<0||decay>1||beta<0||beta>1)return NSEE_V3_INVALID_ARGUMENT;
 for(i=0;i<kd;i++)if(!isfinite(q[i])||!isfinite(k[i]))return NSEE_V3_NUMERIC_ERROR;
 for(j=0;j<vd;j++)if(!isfinite(v[j]))return NSEE_V3_NUMERIC_ERROR;
 for(i=0;i<(uint64_t)kd*vd;i++)if(!isfinite(state[i]))return NSEE_V3_NUMERIC_ERROR;
 for(j=0;j<vd;j++){double pred=0;float delta;for(i=0;i<kd;i++)pred+=(double)k[i]*state[(uint64_t)i*vd+j];delta=beta*(v[j]-(float)pred);for(i=0;i<kd;i++){uint64_t at=(uint64_t)i*vd+j;state[at]=decay*state[at]+k[i]*delta;}}
 for(j=0;j<vd;j++){double y=0;for(i=0;i<kd;i++)y+=(double)q[i]*state[(uint64_t)i*vd+j];out[j]=(float)y;}return NSEE_V3_OK;
}
nsee_v3_status nsee_v3_stream_storage_to_device(nsee_v3_storage_dma_fn transfer,void *ctx,uint64_t src,void *device,uint64_t dst,uint64_t total,uint32_t chunk,uint32_t alignment){
 uint64_t done=0;if(!transfer||!device||!total||!chunk||!alignment||(alignment&(alignment-1u))||src%alignment||dst%alignment||chunk%alignment||total%alignment||src>UINT64_MAX-total||dst>UINT64_MAX-total)return NSEE_V3_INVALID_ARGUMENT;
 while(done<total){uint64_t rem=total-done,amount=rem<chunk?rem:chunk;nsee_v3_status s=transfer(ctx,src+done,device,dst+done,amount);if(s!=NSEE_V3_OK)return s;done+=amount;}return NSEE_V3_OK;
}
nsee_v3_status nsee_v3_validate_device_caps(const nsee_v3_device_caps *c){if(!c||c->abi_version!=NSEE_V3_ABI)return NSEE_V3_INVALID_ARGUMENT;if(c->onchip_memory_bytes<NSEE_V3_ONCHIP_TARGET_BYTES)return NSEE_V3_UNSUPPORTED;if(c->supports_storage_to_device_dma&&(!c->storage_dma_alignment||(c->storage_dma_alignment&(c->storage_dma_alignment-1u))))return NSEE_V3_INVALID_ARGUMENT;return NSEE_V3_OK;}
