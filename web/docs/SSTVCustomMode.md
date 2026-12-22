# SSTV Custom Mode

Defines a custom SSTV mode.

Source library: `nSSTV`

## Overview

This node builds a custom SSTV mode that can be used with the SSTV Encode and SSTV Decode nodes. The mode data is returned as a `SSTV_CUSTOM` dictionary, which can be connected to the `custom_mode` input of the SSTV Encode, SSTV Decode, SSTV Encode Options, or SSTV Decode Options nodes.

## Parameters

- **mode_name**: The name of the custom mode. Default: `Custom Mode`.
- **vis_code**: The VIS code for the mode. Set to `-1` to disable VIS. Default: `101`.
- **width**: The mode width in pixels. Default: `320`.
- **height**: The mode height in pixels. Default: `240`.
- **color**: The color space of the mode. Options: `RGB`, `YCrCb 4:2:0`, `YCrCb`, `PD`, `RGB3`, or `Custom`.
- **pixel_seconds**: The pixel duration in seconds. Default: `0.0`.
- **line_seconds**: The line duration in seconds. Default: `0.5`.
- **sync_seconds**: The sync pulse duration in seconds. Default: `0.000005`.
- **porch_seconds**: The porch duration in seconds. Default: `0.0`.
- **sync_offset**: The sync offset in seconds. Default: `0.0`.
- **leadin_seconds**: The lead-in duration in seconds. Default: `0.0`.
- **rows_per_line**: The number of rows per line. Default: `1`.
- **color_channels**: The color channel definitions, as tuples of `(band, start_offset, duration)`. Use the SSTV Custom Color Channel node to build them.
- **color_channels_odd**: The odd color channel definitions, as tuples of `(band, start_offset, duration)`.
- **color_name**: The color space name for `Custom`. Must be lowercase without punctuation. Only applicable when `color` is set to `Custom`.
- **override_offset**: When `True`, overrides the color channel offsets with the sync and porch seconds instead of using the offsets from `color_channels`. Default: `False`.

## Outputs

- **mode_data**: A `SSTV_CUSTOM` dictionary with the custom mode data.

## Usage

Typical workflow:

1. Optionally add color channels with the SSTV Custom Color Channel node
2. Configure the mode parameters
3. Connect the `mode_data` output to the `custom_mode` input of the SSTV Encode, SSTV Decode, SSTV Encode Options, or SSTV Decode Options node

## Notes

- When `color` is set to `Custom`, `color_name` defines the color space (for example `rgb`, `ycrcb420`, `ycrcb`, `pd`, or `rgb3`).
- When `override_offset` is `True`, the channel offsets are recomputed from `sync_offset`, advancing by each channel duration plus `porch_seconds`.
- The `color` value is mapped to the color space name: `RGB` to `rgb`, `YCrCb 4:2:0` to `ycrcb420`, `YCrCb` to `ycrcb`, and `PD` to `pd`.
