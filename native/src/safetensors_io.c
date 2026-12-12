#include "nsee_safetensors.h"

int nsee_safetensors_read_header(nsee_st_read_at_fn read_at, void *context,
                                 uint64_t file_size, uint8_t *header_buffer,
                                 size_t header_capacity,
                                 nsee_st_tensor *entries, size_t entry_capacity,
                                 nsee_st_file *file_info) {
    uint8_t prefix[8];
    uint64_t header_size = 0;
    size_t count = 0;
    uint64_t i;
    if (!read_at || !header_buffer || !entries || !file_info ||
        file_size < sizeof(prefix)) return 0;
    if (!read_at(context, 0, prefix, sizeof(prefix))) return 0;
    for (i = 0; i < sizeof(prefix); ++i)
        header_size |= ((uint64_t)prefix[i]) << (8u * (unsigned)i);
    if (header_size == 0 || header_size > NSEE_ST_MAX_HEADER ||
        header_size > header_capacity || header_size > file_size - sizeof(prefix))
        return 0;
    if (!read_at(context, sizeof(prefix), header_buffer, (size_t)header_size))
        return 0;
    if (!nsee_safetensors_parse(header_buffer, (size_t)header_size,
                                file_size - sizeof(prefix) - header_size,
                                entries, entry_capacity, &count)) return 0;
    file_info->file_size = file_size;
    file_info->data_offset = sizeof(prefix) + header_size;
    file_info->data_size = file_size - file_info->data_offset;
    file_info->tensor_count = count;
    return 1;
}

int nsee_safetensors_read_tensor_range(nsee_st_read_at_fn read_at, void *context,
                                       const nsee_st_file *file_info,
                                       const nsee_st_tensor *tensor,
                                       uint64_t relative_offset,
                                       void *destination, size_t length) {
    uint64_t tensor_size, absolute_offset;
    if (!read_at || !file_info || !tensor || (!destination && length != 0))
        return 0;
    if (tensor->data_end < tensor->data_begin ||
        tensor->data_end > file_info->data_size) return 0;
    tensor_size = tensor->data_end - tensor->data_begin;
    if (relative_offset > tensor_size ||
        (uint64_t)length > tensor_size - relative_offset) return 0;
    if (file_info->data_offset > UINT64_MAX - tensor->data_begin ||
        file_info->data_offset + tensor->data_begin > UINT64_MAX - relative_offset)
        return 0;
    absolute_offset = file_info->data_offset + tensor->data_begin + relative_offset;
    if (absolute_offset > file_info->file_size ||
        (uint64_t)length > file_info->file_size - absolute_offset) return 0;
    if (length == 0) return 1;
    return read_at(context, absolute_offset, destination, length);
}
