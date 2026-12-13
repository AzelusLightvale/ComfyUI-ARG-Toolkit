import nSSTV
import numpy as np
import torch, torchcodec
from PIL import Image

from pathlib import Path
import os, tempfile, json, inspect


import folder_paths  # This import is handled by ComfyUI, providing paths to their specific folders. For this one, only the temporary folder is used.


class InitNode:
    CATEGORY = "ARG Toolkit/Steganography/"
    FUNCTION = "execute"

    def offset_override(channels=None, initial_offset=0.000, separator_seconds=0.000):
        channels = channels or ()
        result = []
        offset = initial_offset

        for name, _, duration in channels:
            result.append((name, offset, duration))
            offset += duration + separator_seconds

        return tuple(result)


## Encode/Decode functions

class SSTVEncode(InitNode):
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "images": ("IMAGE", {"forceInput": True}),
            },
            "optional": {
                "options": ("SSTV_OPTIONS", {"forceInput": True}),
                "custom_mode": ("SSTV_MODE", {"forceInput": True}),
            }
        }

    RETURN_TYPES = ("AUDIO",)
    RETURN_NAMES = ("encoded_audio",)

    def execute(self, images, options=None, custom_mode=None):
        options = options or {}
        B, H, W, C = images.shape
        temp_dir = folder_paths.get_temp_directory()
        sstv_audio_batch = []
        custom_mode = custom_mode or {}
        json_path = None

        # Due to the sheer absurdity of how nSSTV is set up on the Python library side, 'registry' doesn't exist on decode, and 'custom_modes_json" doesn't exist on encode, which makes it one of the most convoluted platform to code for I've ever touched. This is basically my attempt at making something to check if both can be used.
        if custom_mode and "registry" in inspect.signature(nSSTV.encode).parameters:
            registry = nSSTV.ModeRegistry()
            registry.add_custom_mode(**custom_mode)
        else:
            with tempfile.NamedTemporaryFile(mode="w+b", delete=False, dir=temp_dir, prefix="ARG-Toolkit_SSTV-", suffix=".json") as json_tmp:
                json_path = json_tmp.name
                custom_mode_json = json.dumps(custom_mode, ensure_ascii=False)
                json_bytes = custom_mode_json.encode("utf-8")
                json_tmp.write(json_bytes)


        for i in range(B):
            try:
                with tempfile.NamedTemporaryFile(mode="w+b", delete=False, dir=temp_dir, prefix="ARG-Toolkit_SSTV-", suffix=".png") as img_tmp:
                    img_path = img_tmp.name

                    img_tensor = images[i]
                    img_np = img_tensor.detach().cpu().numpy()

                    if np.issubdtype(img_np.dtype, np.floating):
                        img_np = (img_np * 255).clip(0, 255).astype(np.uint8)

                    Image.fromarray(img_np).convert("RGB").save(img_path, format="PNG")

                # Create temporary audio destination.
                with tempfile.NamedTemporaryFile(mode="w+b", delete=False, dir=temp_dir, prefix="ARG-Toolkit_SSTV-", suffix=".wav") as audio_tmp:
                    audio_path = audio_tmp.name

                registry_point = {"custom_modes_json": json_path if custom_mode and json_path else None} if json_path and os.path.isfile(json_path) else {"registry": registry if custom_mode else None}
                encode_options = {"image": img_path, "wav_out": audio_path, **registry_point, **options,}
                nSSTV.encode(**encode_options)

                sstv_decoder = torchcodec.decoders.AudioDecoder(audio_path)
                sstv_samples = sstv_decoder.get_all_samples()
                sstv_waveform = sstv_samples.data

                match sstv_waveform.ndim:
                    case 1: sstv_waveform = sstv_waveform.unsqueeze(0).unsqueeze(0)
                    case 2: sstv_waveform = sstv_waveform.unsqueeze(0)
                    case _: pass
                sstv_audio_batch.append(sstv_waveform)
                sample_rate = sstv_samples.sample_rate

            finally:
                del sstv_samples
                del sstv_decoder
                for path in (img_path, audio_path, json_path):
                    if path is not None:
                        try:
                            os.remove(path)
                        except FileNotFoundError:
                            pass
        final_set = torch.cat(sstv_audio_batch, dim=0)
        sstv_audio = {"waveform": final_set, "sample_rate": sample_rate}
        return (sstv_audio,)

class SSTVDecode(InitNode):
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "sstv_audio": ("AUDIO", {"forceInput": True,}),
            },
            "optional": {
                "options": ("SSTV_OPTIONS", {"forceInput": True,}),
                "custom_mode": ("SSTV_MODE", {"forceInput": True,}),
            }
        }

    RETURN_TYPES = ("IMAGE",)
    RETURN_NAMES = ("image",)

    def execute(self, sstv_audio, options=None, custom_mode=None):
        options = options or {}
        custom_mode = custom_mode or {}
        temp_dir = folder_paths.get_temp_directory()
        json_path = None
        if custom_mode and "registry" in inspect.signature(nSSTV.decode).parameters:
            registry = nSSTV.ModeRegistry()
            registry.add_custom_mode(**custom_mode)
        else:
            with tempfile.NamedTemporaryFile(mode="w+b", delete=False, dir=temp_dir, prefix="ARG-Toolkit_SSTV-", suffix=".json") as json_tmp:
                json_path = json_tmp.name
                custom_mode_json = json.dumps(custom_mode, ensure_ascii=False)
                json_bytes = custom_mode_json.encode("utf-8")
                json_tmp.write(json_bytes)

        audio_samples: torch.Tensor = sstv_audio["waveform"]
        sample_rate = sstv_audio["sample_rate"]

        B = audio_samples.shape[0]
        decoded_images = []

        for i in range(B):
            wav_path = None
            img_temp_path = None

            try:
                # Encode one batch element into a temporary WAV.
                with tempfile.NamedTemporaryFile(mode="w+b", delete=False, dir=temp_dir, prefix="ARG-Toolkit_SSTV-", suffix=".wav",) as sstv_tmp:
                    wav_path = sstv_tmp.name

                    sstv_encoder = torchcodec.encoders.AudioEncoder(samples=audio_samples[i], sample_rate=sample_rate,)
                    sstv_encoder.to_file_like(sstv_tmp, format="wav")

                # Create a unique temporary PNG destination.
                with tempfile.NamedTemporaryFile(mode="w+b", delete=False, dir=temp_dir, prefix="ARG-Toolkit_SSTV-", suffix=".png",) as img_tmp:
                    img_temp_path = img_tmp.name

                registry_point = {"custom_modes_json": json_path if custom_mode and json_path else None} if json_path and os.path.isfile(json_path) else {"registry": registry if custom_mode else None}
                dec_options = {"audio": wav_path, "out": img_temp_path, **registry_point, **options}
                nSSTV.decode(**dec_options)

                sstv_img = torchcodec.decoders.decode_png(img_temp_path, mode="UNCHANGED", output_dtype="auto",)
                output = (sstv_img.permute(1, 2, 0).unsqueeze(0).float().cpu() / 255.0)
                decoded_images.append(output)

            finally:
                # Remove intermediaries regardless of success or failure.
                for path in (wav_path, img_temp_path, json_path):
                    if path is not None:
                        try:
                            os.remove(path)
                        except FileNotFoundError:
                            pass

        # Combine individual images into a ComfyUI IMAGE batch.
        final_output = torch.cat(decoded_images, dim=0)

        return (final_output,)


## Encode/Decode options and settings

class SSTVEncodeOptions(InitNode):
    RETURN_TYPES = ("SSTV_OPTIONS", "SSTV_MODE",)
    RETURN_NAMES = ("encode_options", "custom_mode")

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "mode": (["Martin M1", "Martin M2", "Scottie S1", "Scottie S2", "Scottie DX", "Robot 12 Color", "Robot 24 Color", "Robot 36", "Robot 72", "PD-50", "PD-90", "PD-120", "PD-160", "PD-180", "PD-240", "PD-290", "MMSSTV MC110-N", "MMSSTV MC140-N", "MMSSTV MC180-N", "MMSSTV MP73", "MMSSTV MP73-N", "MMSSTV MP115", "MMSSTV MP140", "MMSSTV MP140-N", "MMSSTV MP175", "MMSSTV MR73", "MMSSTV MR90", "MMSSTV MR115", "MMSSTV MR140", "MMSSTV MR175", "MMSSTV MR180", "MMSSTV MR240", "MMSSTV MR280", "MMSSTV MR320", "Pasokon P3", "Pasokon P5", "Pasokon P7", "Wraase SC-2 60", "Wraase SC-2 120", "Wraase SC-2 180", "Custom"],{"default": "Martin M1",}),
                "sample_rate": ("INT", {"min": 1, "max": 384000, "default": 48000}),
                "amplitude": ("FLOAT", {"min": 0.00, "max": 1.00, "default": 0.80, "step": 0.01}),
                "callsign": ("STRING", {"multiline": False, "default": ""}),
                "callsign_position": (["Watermark", "Stamp", "Header", "Footer", "Upper-Right Corner", "Lower-Left Corner"], {"default": "Watermark"}),
                "callsign_opacity": ("FLOAT", {"min": 0.00, "max": 1.00, "default": 1.00, "step": 0.01}),
                "image_fit": (["Pad", "Crop", "Stretch"], {"default": "Pad"}),
                "oversample": ("INT", {"default": 4})
            },
            "optional": {
                "custom_mode": ("SSTV_CUSTOM", {"forceInput": True}),
            }
        }

    def execute(self, mode, sample_rate, amplitude, callsign, callsign_position, callsign_opacity, image_fit, oversample, custom_mode=None):
        custom_mode = custom_mode or {}
        img_fit = {
            "Pad": "contain",
            "Crop": "cover",
            "Stretch": "stretch",
        }
        image_fit = img_fit.get(image_fit)

        callsign_pos = {
            "Watermark": "watermark",
            "Stamp": "stamp",
            "Header": "header",
            "Footer": "footer",
            "Upper-Right Corner": "ur",
            "Lower-Left Corner": "ll",
        }
        callsign_position= callsign_pos.get(callsign_position)

        if mode == "Custom":
            mode = custom_mode.get("name")
        else:
            mode = mode

        kwargs = {
            "mode": mode,
            "sample_rate": sample_rate,
            "amplitude": amplitude,
            "callsign": callsign,
            "callsign_position": callsign_position,
            "callsign_opacity": callsign_opacity,
            "image_fit": image_fit,
            "oversample": oversample
        }
        return (kwargs, custom_mode)

class SSTVDecodeOptions(InitNode):
    RETURN_TYPES = ("SSTV_OPTIONS", "SSTV_MODE")
    RETURN_NAMES = ("decode_options", "custom_mode")

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "output_mode": (["Raw", "Polaroid", "Spectrogram", "Stack", "All"], {"default": "Raw"}),
                "auto_levels": ("BOOLEAN", {"default": True, "tooltip": "Auto-stretch contrast."}),
                "denoise": (["Off", "Light", "Medium", "Strong"], {"default": "Light",}),
                "spectrogram_annotation": ("BOOLEAN", {"default": False}),
                "force_mode": (["None", "Martin M1", "Martin M2", "Scottie S1", "Scottie S2", "Scottie DX", "Robot 12 Color", "Robot 24 Color", "Robot 36", "Robot 72", "PD-50", "PD-90", "PD-120", "PD-160", "PD-180", "PD-240", "PD-290", "MMSSTV MC110-N", "MMSSTV MC140-N", "MMSSTV MC180-N", "MMSSTV MP73", "MMSSTV MP73-N", "MMSSTV MP115", "MMSSTV MP140", "MMSSTV MP140-N", "MMSSTV MP175", "MMSSTV MR73", "MMSSTV MR90", "MMSSTV MR115", "MMSSTV MR140", "MMSSTV MR175", "MMSSTV MR180", "MMSSTV MR240", "MMSSTV MR280", "MMSSTV MR320", "Pasokon P3", "Pasokon P5", "Pasokon P7", "Wraase SC-2 60", "Wraase SC-2 120", "Wraase SC-2 180", "Custom"],{"default": "None",}),
            },
            "optional": {
                "custom_mode": ("SSTV_CUSTOM", {"forceInput": True}),
            }
        }

    def execute(self, output_mode: str, auto_levels: bool, denoise: str, spectrogram_annotation: bool, force_mode, custom_mode=None):
        custom_mode = custom_mode or {}
        output_mode = output_mode.lower()
        denoise = denoise.lower()

        match force_mode:
            case "None":
                force_mode= None
            case "Custom":
                force_mode = custom_mode.get("name")
            case _:
                force_mode = force_mode

        kwargs = {
            "output_mode": output_mode,
            "auto_levels": auto_levels,
            "denoise": denoise,
            "diagnostics": spectrogram_annotation,
            "forced_mode_name": force_mode,
        }
        return (kwargs, custom_mode)

## Custom mode register

class SSTVCustomMode(InitNode):
    RETURN_TYPES = ("SSTV_CUSTOM",)
    RETURN_NAMES = ("mode_data",)

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "mode_name": ("STRING", {"default": "Custom Mode", "multiline": False,}),
            },
            "optional": {
                "vis_code": ("INT", {"default": 101, "min": -1, "max": 127}),
                "width": ("INT", {"default": 320, "max": 2**16, "min": 1}),
                "height": ("INT", {"default": 240, "max": 2**16, "min": 1}),
                "color": (["RGB", "YCrCb 4:2:0", "YCrCb", "PD", "RGB3", "Custom"], {"default": "RGB",}),
                "pixel_seconds": ("FLOAT", {"default": 0.000000, "min": 0.000000, "max": 2**16, "step": 0.000001}),
                "line_seconds": ("FLOAT", {"default": 0.500000, "min": 0.000001, "max": 2**16, "step": 0.000001}),
                "sync_seconds": ("FLOAT", {"default": 0.000005, "min": 0.000001, "max": 2**16, "step": 0.000001}),
                "porch_seconds": ("FLOAT", {"default": 0.000000, "max": 2**16, "min": 0.000000, "step": 0.000001}),
                "sync_offset": ("FLOAT", {"default": 0.000000, "min": 0.000000, "max": 2**16, "step": 0.000001}),
                "leadin_seconds": ("FLOAT", {"default": 0.000000, "min": 0.000000, "max": 2^16, "step": 0.000001}),
                "rows_per_line": ("INT", {"default": 1, "min": 1, "max": 2**16, "step": 1}),
                "color_channels": ("SSTV_COLORS", {"forceInput": True,}),
                "color_channels_odd": ("SSTV_COLORS", {"forceInput": True,}),
                "color_name": ("STRING", {"multiline": False, "default": "", "tooltip": "To actually fit in with the other colors, make sure to type in lowercase without any punctuation marks. Only applicable if `color` is set to `Custom`."}),
                "override_offset": ("BOOLEAN", {"default": False, "tooltip": "Normally, both color channels define their own offsets. However, this may cause alignment issues. This switch will override all subsequent offsets from the first one with the sync and porch seconds instead (similar to Martin)."}),
            },
        }

    def execute(self, mode_name, vis_code, width, height, color, pixel_seconds, line_seconds, sync_seconds, porch_seconds, sync_offset, leadin_seconds, rows_per_line, color_name: str, override_offset: bool, color_channels=None, color_channels_odd=None):
        color_channels = color_channels or ()
        color_channels_odd = color_channels_odd or ()

        match color:
            case "Custom": color = color_name.lower().strip()
            case "YCrCb 4:2:0": color = "ycrcb420"
            case _: color = color.lower()

        vis_code = None if vis_code == -1 else vis_code

        color_channels = InitNode.offset_override(color_channels, sync_offset, porch_seconds) if override_offset and color_channels else color_channels
        color_channels_odd = InitNode.offset_override(color_channels_odd, sync_offset, porch_seconds) if override_offset and color_channels_odd else color_channels_odd

        kwargs = {
            "name": mode_name,
            "vis_code": vis_code,
            "pixel_seconds": pixel_seconds,
            "sync_seconds": sync_seconds,
            "porch_seconds": porch_seconds,
            "width": width,
            "height": height,
            "color": color,
            "line_seconds": line_seconds,
            "sync_offset": sync_offset,
            "channels": color_channels,
            "channels_odd": color_channels_odd,
            "leadin_seconds": leadin_seconds,
            "rows_per_line": rows_per_line,
        }
        return (kwargs,)

class SSTVColorChannel(InitNode):
    RETURN_TYPES = ("SSTV_COLORS",)
    RETURN_NAMES = ("color_channels",)

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "color_band": ("STRING", {"multiline": False, "default": "R", "tooltip": "Best to use a single letter or a small combination of letter that represents what color it will be."}),
                "start_offset": ("FLOAT", {"default": 0.006000, "min": 0.000000, "max": 2**16, "step": 0.000001,}),
                "duration": ("FLOAT", {"default": 0.160000, "min": 0.000001, "max": 2**16, "step": 0.000001}),
            },
            "optional": {
                "previous_channel": ("SSTV_COLORS", {"forceInput": True}),
            }
        }

    def execute(self, color_band, start_offset, duration, previous_channel=None):
        previous_channel = previous_channel or ()
        if previous_channel:
            latest_channel = previous_channel[len(previous_channel) - 1]
            start_offset += latest_channel[1] + latest_channel[2]

        channel = (color_band, start_offset, duration)

        return (((*previous_channel, channel) if previous_channel else (channel,)),)

NODE_CLASS_MAPPINGS = {
    "SSTVEncode": SSTVEncode,
    "SSTVDecode": SSTVDecode,
    "SSTVEncodeOptions": SSTVEncodeOptions,
    "SSTVDecodeOptions": SSTVDecodeOptions,
    "SSTVCustomMode": SSTVCustomMode,
    "SSTVColorChannel": SSTVColorChannel,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "SSTVEncode": "SSTV Encode to Audio",
    "SSTVDecode": "SSTV Decode to Image",
    "SSTVEncodeOptions": "SSTV Encoder Options",
    "SSTVDecodeOptions": "SSTV Decoder Options",
    "SSTVCustomMode": "SSTV Custom Mode",
    "SSTVColorChannel": "SSTV Custom Color Channel",
}
