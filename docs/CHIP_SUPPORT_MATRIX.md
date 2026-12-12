# NEXORA Chip and Accelerator Support Matrix

NSEE is designed for phones, tablets, laptops, desktops and workstations. This is a backend roadmap, not a claim that every listed accelerator is already implemented or accessible on every device.

## Mobile and embedded silicon

| Vendor / silicon | CPU | GPU | AI accelerator | Native development path | NSEE status |
|---|---|---|---|---|---|
| Qualcomm Snapdragon mobile | ARM Kryo/Oryon families | Adreno | Hexagon HTP/NPU, HMX/HVX where exposed | Hexagon SDK, Hexagon compiler, platform DSP loader/transport; custom C kernels | First priority; v81 target scaffold |
| Qualcomm Snapdragon X PC | Oryon | Adreno X | Hexagon NPU | Windows ARM64 platform interfaces and Hexagon SDK | Planned |
| MediaTek Dimensity | ARM CPU | Mali/Immortalis or vendor GPU | APU/NPU | MediaTek NeuroPilot/vendor SDK; documented native interfaces | Planned |
| Apple A-series | Apple CPU | Apple GPU | Apple Neural Engine | Core ML / Metal / Accelerate public APIs; custom Metal kernels | Planned |
| Samsung Exynos | ARM CPU | Xclipse/Mali depending generation | NPU | Samsung/Android vendor APIs; Vulkan/NN APIs where supported | Planned |
| Google Tensor | ARM CPU | Mali | Edge TPU/NPU blocks depending generation | Android NN APIs and Google-supported ML interfaces | Planned |
| Huawei Kirin | ARM CPU | Maleoon/Mali depending generation | Da Vinci NPU | Huawei device-specific SDK and supported interfaces | Planned |
| UNISOC | ARM CPU | Mali/PowerVR depending generation | NPU on selected SoCs | Vendor SDK where available | Planned |
| Rockchip RK | ARM CPU | Mali | NPU on selected SoCs | RKNN is a vendor runtime; NSEE must decide per device whether a direct public kernel path exists | Research |
| Amlogic | ARM CPU | Mali | NPU on selected SoCs | Vendor SDK / documented interfaces | Research |
| NVIDIA Jetson | ARM CPU | NVIDIA GPU | Tensor Cores | CUDA, TensorRT or lower-level CUDA kernels; NSEE-owned graph/runtime | Planned |

## PC and workstation silicon

| Vendor | CPU path | GPU / accelerator path | Native technology candidates | NSEE status |
|---|---|---|---|---|
| Intel Core / Core Ultra | x86-64 SIMD, AVX2/AVX-512 where present | Intel Arc / Xe | oneAPI, Level Zero, SYCL, OpenVINO APIs only where explicitly selected; DirectX 12 | Planned |
| Intel NPU | Host CPU | Integrated GPU | Intel NPU driver and supported low-level interfaces; validate public kernel access per generation | Planned |
| AMD Ryzen / Ryzen AI | x86-64 SIMD | Radeon GPU | ROCm/HIP on supported devices, Vulkan, DirectX 12 | Planned |
| AMD XDNA / XDNA 2 | Host CPU | Radeon GPU | AMD Ryzen AI SDK / documented XDNA interfaces | Planned |
| NVIDIA GeForce / RTX / Workstation | x86-64 CPU | CUDA cores and Tensor Cores | CUDA, PTX, cuBLAS-like vendor libraries only as optional kernel primitives; NSEE owns scheduling and graph | Planned |
| Apple M-series | Apple CPU | Apple GPU | Metal, Metal Performance Shaders, Accelerate, Core ML public APIs | Planned |
| Qualcomm Snapdragon X | Oryon | Adreno | Hexagon NPU | Hexagon SDK and documented Windows ARM64 interfaces | Planned |
| ARM PC / embedded | Neoverse/Cortex | Mali | Ethos-U/N, Mali GPU | Arm NN only if chosen as optional adapter; Ethos SDK / CMSIS-NN / Vulkan where supported | Planned |

## Generic portable paths

These are portability layers or APIs, not a substitute for vendor-native optimization:
- C11/C17 reference CPU kernels.
- C++20 host runtime.
- x86 SIMD: SSE, AVX2, AVX-512, AMX where available.
- ARM SIMD: NEON, SVE/SVE2 where available.
- Vulkan compute.
- Direct3D 12 compute.
- Metal compute.
- OpenCL where supported.
- WebGPU for browser-side lightweight workloads.
- Android NNAPI only where device/vendor support is present.

## Capability probing

The device inventory must distinguish:
- hardware physically present;
- OS-visible device;
- installed driver;
- installed SDK/toolchain;
- runtime/firmware availability;
- operation-level support;
- tested kernel availability.

A phone with an NPU does not automatically expose a public API for custom NPU kernels. If a vendor does not expose a documented interface, NSEE reports the accelerator as detected-but-not-programmable and uses another verified backend.

## Per-device profile

Store:
- SoC and board identifier;
- CPU core topology and ISA features;
- GPU model and API versions;
- NPU/DSP model and architecture;
- driver and firmware versions;
- memory capacity and bandwidth where measurable;
- accelerator-local memory size where documented;
- supported dtypes and quantization;
- power/thermal state;
- kernel test report and timestamp.

Do not infer exact chip capabilities from device marketing names alone.
