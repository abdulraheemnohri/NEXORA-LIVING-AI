#include "nsee_safetensors.h"
#include <assert.h>
#include <stdio.h>
#include <string.h>

int main(void) {
    static const uint8_t json[] =
        "{\"__metadata__\":{\"format\":\"pt\"},"
        "\"layer.weight\":{\"dtype\":\"F32\",\"shape\":[2,2],\"data_offsets\":[0,16]},"
        "\"layer.bias\":{\"dtype\":\"F16\",\"shape\":[2],\"data_offsets\":[16,20]}}";
    nsee_st_tensor entries[4]; size_t count=0;
    assert(nsee_safetensors_parse(json,sizeof(json)-1,20,entries,4,&count));
    assert(count==2);
    assert(strcmp(entries[0].name,"layer.weight")==0);
    assert(entries[0].dtype==NSEE_ST_F32 && entries[0].rank==2);
    assert(entries[0].shape[0]==2 && entries[0].shape[1]==2);
    assert(entries[0].data_begin==0 && entries[0].data_end==16);
    assert(entries[1].dtype==NSEE_ST_F16 && entries[1].data_end==20);
    assert(!nsee_safetensors_parse(json,sizeof(json)-1,19,entries,4,&count));
    assert(!nsee_safetensors_parse(json,sizeof(json)-1,20,entries,1,&count));
    {
        static const uint8_t overlap[] =
            "{\"a\":{\"dtype\":\"F32\",\"shape\":[1],\"data_offsets\":[0,4]},"
            "\"b\":{\"dtype\":\"F32\",\"shape\":[1],\"data_offsets\":[2,6]}}";
        assert(!nsee_safetensors_parse(overlap,sizeof(overlap)-1,6,entries,4,&count));
    }
    {
        static const uint8_t wrong[] =
            "{\"a\":{\"dtype\":\"F32\",\"shape\":[2],\"data_offsets\":[0,4]}}";
        assert(!nsee_safetensors_parse(wrong,sizeof(wrong)-1,4,entries,4,&count));
    }
    puts("NSEE safetensors header tests passed");
    return 0;
}
