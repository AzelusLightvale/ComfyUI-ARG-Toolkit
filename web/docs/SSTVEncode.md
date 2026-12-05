# SSTV Encode to Audio

Encodes an image into SSTV (Slow Scan Television) audio.

Source library: `torchcodec`, `torch`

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

## Parameters

- **images**: The input image data (`IMAGE` type). Must be provided as a forced input.
- **options**: Optional `SSTV_OPTIONS` containing configuration for the encoder. If not provided, default options will be used. The options typically include:
  - `mode`: The SSTV mode to use (see supported modes above)
  - `sample_rate`: The audio sample rate in Hz
  - `amplitude`: The audio amplitude (0.0 to 1.0)
  - `callsign`: Your callsign for watermarking
  - `callsign_position`: Position of the callsign watermark
  - `callsign_opacity`: Opacity of the callsign watermark
  - `image_fit`: How to fit the image to the SSTV frame (`pad`, `crop`, or `stretch`)
  - `oversample`: Oversampling factor for better quality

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