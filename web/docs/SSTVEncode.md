# SSTV Encode to Audio

Encodes an image into SSTV (Slow Scan Television) audio.

Source library: `nSSTV`, `torchcodec`, `torch`

## Overview

This node converts an input image into SSTV audio using various analog television transmission modes. The resulting audio can be played through a speaker or saved to a WAV file for later decoding. This is the encoding side of SSTV communication, commonly used by amateur radio operators.

## Modes Supported

The following SSTV modes are available:

- **Martin M1**: The most common SSTV mode, used for black-and-white transmission
- **Martin M2**: An improved version of Martin M1 with better quality
- **Scottie S1**: A simpler mode suitable for limited bandwidth
- **Scottie S2**: An improved version of Scottie S1
- **Scottie DX**: Designed for long-distance communications
- **Robot 12 Color**: A color SSTV mode
- **Robot 24 Color**: A higher-resolution color mode
- **Robot 36**: A color mode with 36 steps
- **Robot 72**: A color mode with 72 steps
- **PD-50, PD-90, PD-120, PD-160, PD-180, PD-240, PD-290**: Slow Scan Television modes developed by PD
- **MMSSTV MC110-N, MC140-N, MC180-N**: MMSSTV mode variants
- **MMSSTV MP73, MP73-N, MP115, MP140, MP140-N, MP175**: Modes for the MMSSTV software
- **MMSSTV MR73, MR90, MR115, MR140, MR175, MR180, MR240, MR280, MR320**: MMSSTV modes
- **Pasokon P3, P5, P7**: Popular Japanese SSTV modes
- **Wraase SC-2 60, SC-2 120, SC-2 180**: Wraase SSTV modes
- **Custom**: A custom mode can be defined with the SSTVCustomMode node

## Parameters

- **images**: The input image data (`IMAGE` type). Must be provided as a forced input.
- **options**: Optional `SSTV_OPTIONS` containing configuration for the encoder. If not provided, default options will be used. The options typically include:
    - `mode`: The SSTV mode to use (see supported modes above)
    - `sample_rate`: The audio sample rate in Hz
    - `amplitude`: The audio amplitude (0.0 to 1.0)
    - `callsign`: Your callsign for watermarking
    - `callsign_position`: Position of the callsign watermark (`watermark`, `stamp`, `header`, `footer`, `ur`, or `ll`)
    - `callsign_opacity`: Opacity of the callsign watermark
    - `image_fit`: How to fit the image to the SSTV frame (`contain`, `cover`, or `stretch`)
    - `oversample`: Oversampling factor for better quality

- **custom_mode**: Optional `SSTV_MODE` containing custom mode data. Use the SSTVCustomMode node to define custom modes.

## Outputs

- **encoded_audio**: The resulting SSTV audio as an `AUDIO` object, containing a waveform and sample rate. This audio can be played through speakers or saved to a file for decoding with the SSTV Decode node.

## Usage

Typical workflow:

1. Provide an input image (`IMAGE` type)
2. Optionally provide SSTV encode options or use defaults
3. The node will output SSTV audio that can be decoded back to an image using the SSTV Decode node

## Notes

- The quality of the SSTV transmission depends on the selected mode and settings
- Some modes are better suited for specific conditions (e.g., Martin modes for audio quality, Robot modes for speed)
- The callsign feature allows you to embed your call sign into the transmitted image for easy identification upon decoding

## Additional Information

The following is a table containing information on all supported SSTV formats. Use this table when you need preliminary information to work with.

| Mode            |   VIS code | Resolution (px) | Color | Duration (s) |     LPM | Line time (ms) | Color sequence |
| --------------- | ---------: | --------------: | ----- | -----------: | ------: | -------------: | -------------- |
| Martin M1       |  44 (0x2C) |       320 × 256 | RGB   |          114 | 134.395 |            446 | G-B-R          |
| Martin M2       |  40 (0x28) |       320 × 256 | RGB   |           58 | 264.553 |            227 | G-B-R          |
| Scottie S1      |  60 (0x3C) |       320 × 256 | RGB   |          110 | 140.115 |            428 | G-B-R          |
| Scottie S2      |  56 (0x38) |       320 × 256 | RGB   |           71 | 216.067 |            278 | G-B-R          |
| Scottie DX      |  76 (0x4C) |       320 × 256 | RGB   |          269 |  57.127 |          1,050 | G-B-R          |
| Robot 12 Color  |   0 (0x00) |       160 × 120 | YCrCb |           12 | 600.000 |            100 | Y-Cr-Cb        |
| Robot 24 Color  |   4 (0x04) |       160 × 120 | YCrCb |           24 | 300.000 |            200 | Y-Cr-Cb        |
| Robot 36        |   8 (0x08) |       320 × 240 | YCrCb |           36 | 400.000 |            150 | Y-Cr-Cb        |
| Robot 72        |  12 (0x0C) |       320 × 240 | YCrCb |           72 | 200.000 |            300 | Y-Cr-Cb        |
| PD-50           |  93 (0x5D) |       320 × 256 | YCrCb |           50 | 309.151 |            194 | Y-RY-BY-Y      |
| PD-90           |  99 (0x63) |       320 × 256 | YCrCb |           90 | 170.687 |            352 | Y-RY-BY-Y      |
| PD-120          |  95 (0x5F) |       640 × 496 | YCrCb |          126 | 235.997 |            254 | Y-RY-BY-Y      |
| PD-160          |  98 (0x62) |       512 × 400 | YCrCb |          161 | 149.177 |            402 | Y-RY-BY-Y      |
| PD-180          |  96 (0x60) |       640 × 496 | YCrCb |          187 | 159.101 |            377 | Y-RY-BY-Y      |
| PD-240          |  97 (0x61) |       640 × 496 | YCrCb |          248 | 120.000 |            500 | Y-RY-BY-Y      |
| PD-290          |  94 (0x5E) |       800 × 616 | YCrCb |          289 | 128.030 |            469 | Y-RY-BY-Y      |
| MMSSTV MC110-N  | N-VIS 0x14 |       320 × 256 | RGB   |          110 | 137.143 |            437 | R-G-B          |
| MMSSTV MC140-N  | N-VIS 0x15 |       320 × 256 | RGB   |          140 | 109.389 |            549 | R-G-B          |
| MMSSTV MC180-N  | N-VIS 0x16 |       320 × 256 | RGB   |          180 |  85.167 |            704 | R-G-B          |
| MMSSTV MP73     |     0x2523 |       320 × 256 | YCrCb |           73 | 210.526 |            285 | Y-RY-BY        |
| MMSSTV MP73-N   | N-VIS 0x02 |       320 × 256 | YCrCb |           73 | 210.526 |            285 | Y-RY-BY        |
| MMSSTV MP115    |     0x2923 |       320 × 256 | YCrCb |          115 | 133.038 |            451 | Y-RY-BY        |
| MMSSTV MP140    |     0x2A23 |       320 × 256 | YCrCb |          140 | 110.092 |            545 | Y-RY-BY        |
| MMSSTV MP140-N  | N-VIS 0x05 |       320 × 256 | YCrCb |          140 | 110.092 |            545 | Y-RY-BY        |
| MMSSTV MP175    |     0x2C23 |       320 × 256 | YCrCb |          175 |  87.591 |            685 | Y-RY-BY        |
| MMSSTV MR73     |     0x4523 |       320 × 256 | YCrCb |           73 | 419.141 |            143 | Y-RY-BY        |
| MMSSTV MR90     |     0x4623 |       320 × 256 | YCrCb |           90 | 340.619 |            176 | Y-RY-BY        |
| MMSSTV MR115    |     0x4923 |       320 × 256 | YCrCb |          115 | 266.489 |            225 | Y-RY-BY        |
| MMSSTV MR140    |     0x4A23 |       320 × 256 | YCrCb |          140 | 218.858 |            274 | Y-RY-BY        |
| MMSSTV MR175    |     0x4C23 |       320 × 256 | YCrCb |          175 | 175.362 |            342 | Y-RY-BY        |
| MMSSTV MR180    |     0x8523 |       640 × 496 | YCrCb |          180 | 330.306 |            182 | Y-RY-BY        |
| MMSSTV MR240    |     0x8623 |       640 × 496 | YCrCb |          240 | 248.293 |            242 | Y-RY-BY        |
| MMSSTV MR280    |     0x8923 |       640 × 496 | YCrCb |          280 | 212.277 |            283 | Y-RY-BY        |
| MMSSTV MR320    |     0x8A23 |       640 × 496 | YCrCb |          320 | 185.960 |            323 | Y-RY-BY        |
| Pasokon P3      | 113 (0x71) |       640 × 496 | RGB   |          203 | 146.565 |            409 | R-G-B          |
| Pasokon P5      | 114 (0x72) |       640 × 496 | RGB   |          305 |  97.710 |            614 | R-G-B          |
| Pasokon P7      | 115 (0x73) |       640 × 496 | RGB   |          406 |  73.282 |            819 | R-G-B          |
| Wraase SC-2 60  |  59 (0x3B) |       320 × 256 | RGB   |           62 | 249.600 |            240 | R-G-B          |
| Wraase SC-2 120 |  63 (0x3F) |       320 × 256 | RGB   |          122 | 126.175 |            476 | R-G-B          |
| Wraase SC-2 180 |  55 (0x37) |       320 × 256 | RGB   |          182 |  84.383 |            711 | R-G-B          |

- **Note #1:** The MMSSTV extended VIS values are 16-bit identifiers, not ordinary 8-bit VIS codes. The N-VIS identifiers are a separate narrow-band identification scheme. Software must support the corresponding identification system for automatic recognition.

- **Note #2:** The LPM and line-time values are derived from the published reference line rates. They are useful for comparing scan speeds, but are not substitutes for complete decoder timing specifications.
