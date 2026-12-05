import nSSTV
import numpy as np
import torch, torchcodec
from PIL import Image

from pathlib import Path
import os, tempfile


import folder_paths  # This import is handled by ComfyUI. This is a very jank solution, but it works, so don't ask.


class InitNode:
    CATEGORY = "ARG Toolkit/Steganography/"
    FUNCTION = "execute"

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
            }
        }

    RETURN_TYPES = ("AUDIO",)
    RETURN_NAMES = ("encoded_audio",)

    def execute(self, images, options=None):
        options = options or {}
        B, H, W, C = images.shape
        temp_dir = folder_paths.get_temp_directory()
        sstv_audio_batch = []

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

                encode_options = {"image": img_path, "wav_out": audio_path, **options,}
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
                for path in (img_path, audio_path):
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
            }
        }

    RETURN_TYPES = ("IMAGE",)
    RETURN_NAMES = ("image",)

    def execute(self, sstv_audio, options=None):
        options = options or {}
        temp_dir = folder_paths.get_temp_directory()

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

                defaults = {"audio": wav_path, "out": img_temp_path,}
                dec_options = {**defaults, **options}

                nSSTV.decode(**dec_options)

                sstv_img = torchcodec.decoders.decode_png(img_temp_path, mode="UNCHANGED", output_dtype="auto",)

                output = (sstv_img.permute(1, 2, 0).unsqueeze(0).float().cpu() / 255.0)

                decoded_images.append(output)

            finally:
                # Remove intermediaries regardless of success or failure.
                for path in (wav_path, img_temp_path):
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
    RETURN_TYPES = ("SSTV_OPTIONS",)
    RETURN_NAMES = ("encode_options",)

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "mode": (["Martin M1", "Martin M2", "Scottie S1", "Scottie S2", "Scottie DX", "Robot 12 Color", "Robot 24 Color", "Robot 36", "Robot 72", "PD-50", "PD-90", "PD-120", "PD-160", "PD-180", "PD-240", "PD-290", "MMSSTV MC110-N", "MMSSTV MC140-N", "MMSSTV MC180-N", "MMSSTV MP73", "MMSSTV MP73-N", "MMSSTV MP115", "MMSSTV MP140", "MMSSTV MP140-N", "MMSSTV MP175", "MMSSTV MR73", "MMSSTV MR90", "MMSSTV MR115", "MMSSTV MR140", "MMSSTV MR175", "MMSSTV MR180", "MMSSTV MR240", "MMSSTV MR280", "MMSSTV MR320", "Pasokon P3", "Pasokon P5", "Pasokon P7", "Wraase SC-2 60", "Wraase SC-2 120", "Wraase SC-2 180",],{"default": "Martin M1",}),
                "sample_rate": ("INT", {"min": 1, "max": 384000, "default": 48000}),
                "amplitude": ("FLOAT", {"min": 0.00, "max": 1.00, "default": 0.80}),
                "callsign": ("STRING", {"multiline": False, "default": ""}),
                "callsign_position": (["Watermark", "Stamp", "Header", "Footer", "Upper-Right Corner", "Lower-Left Corner"], {"default": "watermark"}),
                "callsign_opacity": ("FLOAT", {"min": 0.00, "max": 1.00, "default": 1.00}),
                "image_fit": (["pad", "crop", "stretch"], {"default": "pad"}),
                "oversample": ("INT", {"default": 4})
            }
        }

    def execute(self, mode, sample_rate, amplitude, callsign, callsign_position, callsign_opacity, image_fit, oversample):
        img_fit = {
            "pad": "contain",
            "crop": "cover",
            "stretch": "stretch",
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
        return (kwargs,)

class SSTVDecodeOptions(InitNode):
    RETURN_TYPES = ("SSTV_OPTIONS",)
    RETURN_NAMES = ("decode_options",)

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "output_mode": (["Raw", "Polaroid", "Spectrogram", "Stack", "All"], {"default": "Raw"}),
                "auto_levels": ("BOOLEAN", {"default": True, "tooltip": "Auto-stretch contrast."}),
                "denoise": (["Off", "Light", "Medium", "Strong"], {"default": "Light",}),
                "spectrogram_annotation": ("BOOLEAN", {"default": False})
            }
        }

    def execute(self, output_mode: str, auto_levels: bool, denoise: str, spectrogram_annotation: bool):
        output_mode = output_mode.lower()
        denoise = denoise.lower()
        kwargs = {
            "output_mode": output_mode,
            "auto_levels": auto_levels,
            "denoise": denoise,
            "diagnostics": spectrogram_annotation,
        }
        return (kwargs,)

NODE_CLASS_MAPPINGS = {
    "SSTVEncode": SSTVEncode,
    "SSTVDecode": SSTVDecode,
    "SSTVEncodeOptions": SSTVEncodeOptions,
    "SSTVDecodeOptions": SSTVDecodeOptions,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "SSTVEncode": "SSTV Encode to Audio",
    "SSTVDecode": "SSTV Decode to Image",
    "SSTVEncodeOptions": "SSTV Encoder Options",
    "SSTVDecodeOptions": "SSTV Decoder Options",
}
