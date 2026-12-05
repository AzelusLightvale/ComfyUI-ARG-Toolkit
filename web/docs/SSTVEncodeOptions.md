# SSTV Encoder Options

Configuration options for SSTV encoding.

## Overview

This node provides configuration options for the SSTV Encode node. The options determine how the image is converted to SSTV audio, including the transmission mode, audio parameters, and watermark settings.

## Parameters

- **mode**: The SSTV transmission mode to use. Options include:
  - **Martin M1**: The most common SSTV mode for black-and-white transmission
  - **Martin M2**: Improved version of Martin M1
  - **Scottie S1**: Simpler mode for limited bandwidth
  - **Scottie S2**: Improved version of Scottie S1
  - **Scottie DX**: Mode for long-distance communications
  - **Robot 12 Color**: Color SSTV mode with 12 steps
  - **Robot 24 Color**: Color SSTV mode with 24 steps
  - **Robot 36**: Color SSTV mode with 36 steps
  - **Robot 72**: Color SSTV mode with 72 steps
  - **PD-50, PD-90, PD-120, PD-160, PD-180, PD-240, PD-290**: PD SSTV modes
  - **MMSSTV MC110-N, MC140-N, MC180-N**: MMSSTV mode variants
  - **MMSSTV MP73, MP73-N, MP115, MP140, MP140-N, MP175**: MMSSTV modes
  - **MMSSTV MR73, MR90, MR115, MR140, MR175, MR180, MR240, MR280, MR320**: MMSSTV modes
  - **Pasokon P3, P5, P7**: Popular Japanese SSTV modes
  - **Wraase SC-2 60, SC-2 120, SC-2 180**: Wraase SSTV modes

- **sample_rate**: The audio sample rate in Hz. Default: 48000. Common values include 48000, 96000, 384000.

- **amplitude**: The audio amplitude (0.0 to 1.0). Default: 0.80. Controls the loudness of the transmitted SSTV signal.

- **callsign**: Your callsign text to be watermarked onto the transmitted image. Default: empty string.

- **callsign_position**: Position of the callsign watermark on the image. Options:
  - **Watermark**: Standard watermark position
  - **Stamp**: Stamp-style watermark
  - **Header**: Header position
  - **Footer**: Footer position
  - **Upper-Right Corner**: Top-right corner
  - **Lower-Left Corner**: Bottom-left corner
  Default: watermark

- **callsign_opacity**: Opacity of the callsign watermark (0.0 to 1.0). Default: 1.0. Controls how visible the callsign is on the image.

- **image_fit**: How to fit the input image to the SSTV frame. Options:
  - **pad**: Keep aspect ratio and pad with black bars (default)
  - **crop**: Crop the image to fit the frame
  - **stretch**: Stretch the image to fill the frame

- **oversample**: Oversampling factor for better audio quality. Higher values improve quality but increase processing time. Default: 4.

## Outputs

- **encode_options**: A `SSTV_OPTIONS` dictionary containing all the configured options, to be passed to the SSTV Encode node.

## Usage

These options can be provided individually or as a pre-configured `SSTV_OPTIONS` dictionary. When using the SSTV Encode node, you can either:
1. Provide each option separately
2. Use the SSTV Encoder Options node to generate the options dictionary
3. Provide the options dictionary directly

## Notes

- The mode must match between encoding and decoding for successful round-trip transmission
- Callsign positioning and opacity affect the visual appearance of the transmitted image
- Oversampling can help reduce artifacts but increases computation time
- Different modes have different optimal sample rates and parameters