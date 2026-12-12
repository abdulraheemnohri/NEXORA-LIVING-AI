#include "nsee_safetensors.h"
#include <ctype.h>
#include <string.h>

typedef struct parser { const uint8_t *p; size_t n, i; } parser;

static void ws(parser *p) { while (p->i < p->n && (p->p[p->i]==' ' || p->p[p->i]=='\n' || p->p[p->i]=='\r' || p->p[p->i]=='\t')) ++p->i; }
static int take(parser *p, uint8_t c) { ws(p); if (p->i >= p->n || p->p[p->i] != c) return 0; ++p->i; return 1; }
static int hex4(parser *p, uint32_t *v) {
    unsigned k; uint32_t x=0;
    if (p->n-p->i < 4) return 0;
    for(k=0;k<4;k++){ uint8_t c=p->p[p->i++]; x<<=4; if(c>='0'&&c<='9')x|=c-'0'; else if(c>='a'&&c<='f')x|=c-'a'+10; else if(c>='A'&&c<='F')x|=c-'A'+10; else return 0; }
    *v=x; return 1;
}
static int string_value(parser *p, char *out, size_t cap) {
    size_t used=0; if(!take(p,'"'))return 0;
    while(p->i<p->n){ uint8_t c=p->p[p->i++]; if(c=='"'){ if(out && cap) out[used]='\0'; return 1; }
        if(c<0x20)return 0;
        if(c=='\\'){ uint32_t u; if(p->i>=p->n)return 0; c=p->p[p->i++];
            if(c=='"'||c=='\\'||c=='/'){}
            else if(c=='b')c='\b'; else if(c=='f')c='\f'; else if(c=='n')c='\n'; else if(c=='r')c='\r'; else if(c=='t')c='\t';
            else if(c=='u'){ if(!hex4(p,&u) || u>0x7f)return 0; c=(uint8_t)u; }
            else return 0;
        }
        if(out){ if(used+1>=cap)return 0; out[used]=(char)c; } ++used;
    } return 0;
}
static int number(parser *p, uint64_t *v) {
    uint64_t x=0; size_t start; ws(p); start=p->i;
    if(p->i<p->n && p->p[p->i]=='-')return 0;
    while(p->i<p->n && isdigit((unsigned char)p->p[p->i])){ unsigned d=p->p[p->i++]-'0'; if(x>(UINT64_MAX-d)/10)return 0; x=x*10+d; }
    if(p->i==start)return 0;
    if(p->i<p->n && (p->p[p->i]=='.'||p->p[p->i]=='e'||p->p[p->i]=='E'))return 0;
    *v=x; return 1;
}
static int skip_value(parser *p, unsigned depth);
static int skip_array(parser *p, unsigned depth) {
    if(depth>32 || !take(p,'[')) return 0;\n    ws(p);\n    if(take(p,']')) return 1;
    do { if(!skip_value(p,depth+1))return 0; ws(p); if(take(p,']'))return 1; } while(take(p,','));
    return 0;
}
static int skip_object(parser *p, unsigned depth) {
    if(depth>32 || !take(p,'{')) return 0;\n    ws(p);\n    if(take(p,'}')) return 1;
    do { if(!string_value(p,0,0) || !take(p,':') || !skip_value(p,depth+1))return 0; ws(p); if(take(p,'}'))return 1; } while(take(p,','));
    return 0;
}
static int skip_value(parser *p, unsigned depth) {
    ws(p); if(p->i>=p->n)return 0;
    if(p->p[p->i]=='"')return string_value(p,0,0);
    if(p->p[p->i]=='{')return skip_object(p,depth+1);
    if(p->p[p->i]=='[')return skip_array(p,depth+1);
    if(p->p[p->i]=='-' || isdigit((unsigned char)p->p[p->i])){ uint64_t v; return number(p,&v); }
    if(p->n-p->i>=4 && memcmp(p->p+p->i,"true",4)==0){p->i+=4;return 1;}
    if(p->n-p->i>=5 && memcmp(p->p+p->i,"false",5)==0){p->i+=5;return 1;}
    if(p->n-p->i>=4 && memcmp(p->p+p->i,"null",4)==0){p->i+=4;return 1;}
    return 0;
}
static int dtype_value(const char *s, nsee_st_dtype *d, uint64_t *bytes) {
#define D(name, value, size) if(strcmp(s,name)==0){*d=value;*bytes=size;return 1;}
    D("F16",NSEE_ST_F16,2) D("BF16",NSEE_ST_BF16,2) D("F32",NSEE_ST_F32,4) D("F64",NSEE_ST_F64,8)
    D("I8",NSEE_ST_I8,1) D("U8",NSEE_ST_U8,1) D("I16",NSEE_ST_I16,2) D("I32",NSEE_ST_I32,4)
    D("I64",NSEE_ST_I64,8) D("BOOL",NSEE_ST_BOOL,1)
#undef D
    return 0;
}
static int parse_u64_array(parser *p, uint64_t *a, size_t cap, size_t *count) {
    size_t n=0; if(!take(p,'['))return 0; ws(p); if(take(p,']')){*count=0;return 1;}
    do { if(n>=cap || !number(p,&a[n++]))return 0; ws(p); if(take(p,']')){*count=n;return 1;} } while(take(p,','));
    return 0;
}
static int parse_tensor(parser *p, const char *name, uint64_t data_size, nsee_st_tensor *out) {
    char key[32], dtype[16]; uint64_t shape[NSEE_ST_MAX_RANK], offsets[2], item_bytes=0, elements=1;
    size_t rank=0, offset_count=0; int got_dtype=0,got_shape=0,got_offsets=0;
    memset(out,0,sizeof(*out)); if(strlen(name)>=sizeof(out->name) || !take(p,'{'))return 0; strcpy(out->name,name);
    ws(p); if(take(p,'}'))return 0;
    do {
        if(!string_value(p,key,sizeof(key)) || !take(p,':'))return 0;
        if(strcmp(key,"dtype")==0){ if(got_dtype || !string_value(p,dtype,sizeof(dtype)))return 0; got_dtype=1; }
        else if(strcmp(key,"shape")==0){ if(got_shape || !parse_u64_array(p,shape,NSEE_ST_MAX_RANK,&rank))return 0; got_shape=1; }
        else if(strcmp(key,"data_offsets")==0){ if(got_offsets || !parse_u64_array(p,offsets,2,&offset_count))return 0; got_offsets=1; }
        else if(!skip_value(p,0))return 0;
        ws(p); if(take(p,'}'))break;
    } while(take(p,','));
    if(!got_dtype||!got_shape||!got_offsets||offset_count!=2||rank==0||!dtype_value(dtype,&out->dtype,&item_bytes))return 0;
    for(size_t i=0;i<rank;i++){ if(shape[i]==0 || elements>UINT64_MAX/shape[i])return 0; elements*=shape[i]; out->shape[i]=shape[i]; }
    if(elements>UINT64_MAX/item_bytes || offsets[1]<offsets[0] || offsets[1]>data_size || offsets[1]-offsets[0]!=elements*item_bytes)return 0;
    out->rank=(uint32_t)rank; out->data_begin=offsets[0]; out->data_end=offsets[1]; return 1;
}
int nsee_safetensors_parse(const uint8_t *header, size_t header_size, uint64_t data_size,
                           nsee_st_tensor *entries, size_t capacity, size_t *count) {
    parser p; size_t n=0,j; char key[NSEE_ST_MAX_NAME];
    if(!header||!entries||!count||header_size==0||header_size>NSEE_ST_MAX_HEADER||capacity==0)return 0;
    p.p=header;p.n=header_size;p.i=0; if(!take(&p,'{'))return 0; ws(&p);
    if(take(&p,'}'))return 0;
    do {
        if(!string_value(&p,key,sizeof(key))||!take(&p,':'))return 0;
        if(strcmp(key,"__metadata__")==0){ if(!skip_value(&p,0))return 0; }
        else {
            if(n>=capacity || !parse_tensor(&p,key,data_size,&entries[n]))return 0;
            for(j=0;j<n;j++){
                if(strcmp(entries[j].name,entries[n].name)==0)return 0;
                if(entries[j].data_begin<entries[n].data_end && entries[n].data_begin<entries[j].data_end)return 0;
            }
            ++n;
        }
        ws(&p); if(take(&p,'}'))break;
    } while(take(&p,','));
    ws(&p); if(p.i!=p.n || n==0)return 0; *count=n; return 1;
}
