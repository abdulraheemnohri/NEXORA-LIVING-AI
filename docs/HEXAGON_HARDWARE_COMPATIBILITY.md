# Hexagon Hardware Compatibility and Validation

## Compatibility is device-specific

A Qualcomm Hexagon generation name is not sufficient to establish that an Android app can execute custom kernels. Validate the exact SoC, Hexagon generation, firmware, Android build, compiler/toolchain, memory interface and permissions.

Qualcomm's public overview describes the Hexagon accelerator as a combination of scalar, vector and tensor/matrix compute with shared memory: https://www.qualcomm.com/processors/hexagon. It does not provide a universal public contract for every v81 device's low-level programming interfaces.

## Device capability record

Each tested device must record:

| Field | Required value |
|---|---|
| Manufacturer/model | Exact retail and board identifier |
| SoC | Exact Snapdragon platform / SoC ID |
| Hexagon target | Reported generation and revision |
| Firmware | DSP/HTP firmware build |
| OS | Android version and build fingerprint |
| Toolchain | Compiler name/version and target triple |
| Access path | Public/vendor-supported interface and permissions |
| Local memory | Reported usable capacity, not assumed capacity |
| Matrix engine | Verified instruction/kernel access |
| DMA | Verified source/destination and alignment rules |
| Storage | UFS version, filesystem, read APIs and measured latency |
| Thermal | Sustained frequency and throttling behavior |

## Target matrix

| Device class | NHNE status | Reason |
|---|---|---|
| Qualcomm device with verified Hexagon v81 access and toolchain | Candidate native target | Must pass physical-device bring-up |
| Qualcomm device with another Hexagon generation | Separate port required | v81 kernels are not assumed compatible |
| Google Tensor / non-Qualcomm device | CPU reference backend unless another supported accelerator backend is built | No Qualcomm Hexagon v81 target |
| Windows x64 development PC | CPU reference and simulation/test harness | Not a Hexagon device |
| Unknown Android device | Detect and report unsupported until verified | Do not infer from brand alone |

## Pixel 6 note

Google Pixel 6 uses Google's Tensor platform, not a Qualcomm Hexagon v81 platform. It can run the NEXORA app and portable C reference engine, but it is not a target for the Qualcomm Hexagon v81 backend. Do not advertise Hexagon NPU acceleration on that device.

## Release labels

- **CPU reference:** portable C kernels verified on host/device CPU.
- **Hexagon compile-only:** target code compiles; no physical device proof.
- **Hexagon smoke-tested:** basic kernels execute on exact device.
- **Hexagon validated:** operator parity, memory, stability and thermal tests pass.
- **Production qualified:** sustained performance and reliability gates pass on named device/firmware.

Never display a higher status than the latest successful evidence supports.
