# SSTV Custom Color Channel

Defines a custom SSTV color channel.

Source library: `nSSTV`

## Overview

This node builds a custom SSTV color channel, as a tuple of `(color_band, start_offset, duration)`. Multiple channels can be chained by connecting the output back to the `previous_channel` input.

## Parameters

- **color_band**: The color band letter or small combination of letters. Default: `R`.
- **start_offset**: The start offset of the channel in seconds. Default: `0.006`.
- **duration**: The duration of the channel in seconds. Default: `0.160`.
- **previous_channel**: A `SSTV_COLORS` tuple of previously defined channels.

## Outputs

- **color_channels**: A `SSTV_COLORS` tuple of `(band, start_offset, duration)` tuples.

## Usage

Typical workflow:

1. Configure the channel band, start offset, and duration
2. Optionally connect a previous channel to advance the start offset
3. Collect the output channels in the `color_channels` or `color_channels_odd` input of the SSTVCustomMode node

## Notes

When `previous_channel` is connected, the start offset of the new channel is advanced by the previous channel's start offset plus its duration. To chain channels sequentially, leave `start_offset` at `0` for each new channel.
