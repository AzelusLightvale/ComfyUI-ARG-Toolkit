# SSTV Decode to Image

Decodes SSTV (Slow Scan Television) audio into an image.

Source library: `nSSTV`, `torchcodec`, `torch`

## Overview

This node converts SSTV audio back into a visual image. SSTV is a method of transmitting pictures via radio using audio frequencies. This node is the decoding side of SSTV communication, allowing you to recover the original image from audio that was encoded using the SSTV Encode node or traditional SSTV hardware.

## Supported Modes

The following SSTV modes are supported for decoding (must match the encoding mode):

- **Martin M1**: The most common SSTV mode, used for black-and-white transmission
- **Martin M2**: An improved version of Martin M1 with better quality
- **Scottie S1**: A simpler mode suitable for limited bandwidth
- **Scottie S2**: An improved version of Scottie S1
- **Scottie DX**: Designed for long-distance communications
- **Robot 12 Color, Robot 24 Color, Robot 36, Robot 72**: Color SSTV modes
- **PD-50, PD-90, PD-120, PD-160, PD-180, PD-240, PD-290**: Slow Scan Television modes developed by PD
- **MMSSTV MC110-N, MC140-N, MC180-N, MP73, MP73-N, MP115, MP140, MP140-N, MP175**: MMSSTV software modes
- **MMSSTV MR73, MR90, MR115, MR140, MR175, MR180, MR240, MR280, MR320**: MMSSTV modes
- **Pasokon P3, P5, P7**: Popular Japanese SSTV modes
- **Wraase SC-2 60, SC-2 120, SC-2 180**: Wraase SSTV modes
- **Custom**: A custom mode can be defined with the SSTVCustomMode node

## Parameters

- **sstv_audio**: The input SSTV audio data (`AUDIO` type). Must be provided as a forced input. This should be the audio output from the SSTV Encode node or audio recorded from an SSTV transmission.
- **options**: Optional `SSTV_OPTIONS` containing configuration for the decoder. If not provided, default options will be used. The options typically include:
    - `output_mode`: How to present the decoded image (`raw`, `polaroid`, `spectrogram`, `stack`, or `all`)
    - `auto_levels`: Whether to automatically adjust contrast
    - `denoise`: Denoise level (`off`, `light`, `medium`, or `strong`)
    - `diagnostics`: Whether to include spectrogram annotations in the output
    - `forced_mode_name`: The SSTV mode used during encoding (must match the encoding mode)

- **custom_mode**: Optional `SSTV_MODE` containing custom mode data. Use the SSTVCustomMode node to define custom modes.

## Outputs

- **image**: The decoded image as an `IMAGE` object. The image represents the recovered picture from the SSTV transmission.

## Decode Options

The decoder supports multiple output modes. The `output_mode` option value is lowercased:

- **Raw**: The basic decoded image
- **Polaroid**: The image with a polaroid-style frame
- **Spectrogram**: A spectrogram representation of the SSTV audio
- **Stack**: Multiple decoded frames stacked together
- **All**: All available output modes combined

## Usage

Typical workflow:

1. Provide SSTV audio input (`AUDIO` type)
2. Optionally specify the SSTV mode used during encoding (or let the auto-detect determine it)
3. Optionally configure decode options
4. The node will output the decoded image

## Notes

- The audio should be in WAV format with the correct sample rate for best results
- If the audio was not recorded properly (clipping, wrong sample rate, noise), the decoded image may be corrupted
- Some modes may require specific settings (sample rate, amplitude) for successful decoding
- The auto-detection feature can often determine the mode from the audio, but specifying the mode explicitly often yields better results
