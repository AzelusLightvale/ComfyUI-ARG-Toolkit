# SSTV Decoder Options

Configuration options for SSTV decoding.

## Overview

This node provides configuration options for the SSTV Decode node. The options determine how the SSTV audio is decoded back into an image, including output mode, denoising, and annotation settings.

## Parameters

- **output_mode**: How to present the decoded image. Options:
    - **Raw**: The basic decoded image
    - **Polaroid**: The image with a polaroid-style frame
    - **Spectrogram**: A spectrogram representation of the SSTV audio
    - **Stack**: Multiple decoded frames stacked together
    - **All**: All available output modes combined
      Default: Raw. The value is lowercased in the output dictionary.

- **auto_levels**: When `True`, automatically adjusts the contrast of the decoded image. Default: `True`. This helps improve image quality when the SSTV signal has varying strength.

- **denoise**: Level of denoising to apply to the decoded image. Options:
    - **Off**: No denoising
    - **Light**: Light denoising
    - **Medium**: Medium denoising
    - **Strong**: Strong denoising
      Default: Light. Helps reduce artifacts and noise in the decoded image. The value is lowercased in the output dictionary.

- **spectrogram_annotation**: When `True`, includes spectrogram annotations in the output. This can be useful for visualizing the frequency content of the SSTV signal. Default: `False`. Passed to the decoder as the `diagnostics` option.

- **force_mode**: Which mode to force. Options:
    - **None**: Auto-detect the mode (default)
    - **Custom**: Use the custom mode data provided on the `custom_mode` input
    - Any supported SSTV mode name

## Outputs

- **decode_options**: A `SSTV_OPTIONS` dictionary containing `output_mode` (lowercase), `auto_levels`, `denoise` (lowercase), `diagnostics`, and `forced_mode_name`, to be passed to the SSTV Decode node.
- **custom_mode**: A `SSTV_MODE` dictionary with the custom mode data, when a custom mode is used.

## Usage

These options can be provided individually or as a pre-configured `SSTV_OPTIONS` dictionary. When using the SSTV Decode node, you can either:

1. Provide each option separately
2. Use the SSTV Decoder Options node to generate the options dictionary
3. Provide the options dictionary directly

## Notes

- The `output_mode` should match the desired output format for your use case
- `auto_levels` is generally recommended for best image quality, but may need to be disabled for certain SSTV modes
- `denoise` can help improve image quality if the received SSTV signal was noisy, but excessive denoising may remove legitimate image details
- `spectrogram_annotation` is passed to the decoder as `diagnostics` and is primarily for debugging and visualization purposes
- The decode options should match the encode options used during transmission for best results
