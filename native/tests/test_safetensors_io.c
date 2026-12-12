#include "nsee_safetensors.h"
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>

typedef struct memory_source { const uint8_t *bytes; size_t size; } memory_source;

static int memory_read(void *context, uint64_t offset, void *destination, size_t length) {
    memory_source *source = (memory_source *)context;
    if (offset > source->size || length > source->size - (size_t)offset) return 0;
    memcpy(destination, source->bytes + (size_t)offset, length);
    return 1;
}

static void put_u64_le(uint8_t *p, uint64_t value) {
    unsigned i;
    for (i = 0; i < 8; ++i) p[i] = (uint8_t)(value >> (8u * i));
}

int main(void) {
    static const char json[] =
        "{\"weight\":{\"dtype\":\"F32\",\"shape\":[2],\"data_offsets\":[0,8]}}";
    uint8_t file_bytes[8 + sizeof(json) - 1 + 8];
    uint8_t header[256], output[8];
    nsee_st_tensor tensors[2];
    nsee_st_file info;
    memory_source source;
    size_t i;
    put_u64_le(file_bytes, sizeof(json) - 1);
    memcpy(file_bytes + 8, json, sizeof(json) - 1);
    for (i = 0; i < 8; ++i) file_bytes[8 + sizeof(json) - 1 + i] = (uint8_t)(0xA0u + i);
    source.bytes = file_bytes;
    source.size = sizeof(file_bytes);

    assert(nsee_safetensors_read_header(memory_read, &source, source.size,
                                        header, sizeof(header), tensors, 2, &info));
    assert(info.data_offset == 8 + sizeof(json) - 1);
    assert(info.data_size == 8);
    assert(info.tensor_count == 1);
    assert(strcmp(tensors[0].name, "weight") == 0);
    assert(nsee_safetensors_read_tensor_range(memory_read, &source, &info,
                                              &tensors[0], 0, output, sizeof(output)));
    assert(memcmp(output, file_bytes + info.data_offset, sizeof(output)) == 0);
    assert(!nsee_safetensors_read_tensor_range(memory_read, &source, &info,
                                               &tensors[0], 1, output, sizeof(output)));
    assert(!nsee_safetensors_read_header(memory_read, &source, source.size - 1,
                                         header, sizeof(header), tensors, 2, &info));
    puts("safetensors file reader tests passed");
    return 0;
}
