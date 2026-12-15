import sys
import tempfile
import types

# src.sstv imports ComfyUI's folder_paths at module level, which is only
# available inside ComfyUI. Provide a minimal stub when running the tests
# outside of ComfyUI.
try:
    import folder_paths  # noqa: F401
except ImportError:
    _folder_paths_stub = types.ModuleType("folder_paths")
    _folder_paths_stub.get_temp_directory = lambda: tempfile.gettempdir()  # ty: ignore[unresolved-attribute]
    sys.modules["folder_paths"] = _folder_paths_stub

import numpy as np
import pytest
import torch
from PIL import Image

import nSSTV
import torchcodec

from src import sstv
from src.sstv import SSTVDecode, SSTVDecodeOptions, SSTVEncode, SSTVEncodeOptions, SSTVCustomMode, SSTVColorChannel


# NOTE: Tests exercising SSTVEncode.execute without a custom mode were
# intentionally not carried over: the default path is broken in the source
# (it passes an unsupported `custom_modes_json=None` keyword to nSSTV.encode).
# See issues/SSTV-source-bugs.md.

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def make_base_image(height=64, width=64):
    arr = np.zeros((height, width, 3), dtype=np.uint8)
    arr[..., 0] = 128
    arr[..., 1] = np.linspace(0, 255, width, dtype=np.uint8)[None, :]
    arr[..., 2] = np.linspace(0, 255, height, dtype=np.uint8)[:, None]
    return arr


def make_encoded_audio(tmp_path):
    """Encode a simple image directly with nSSTV and return the audio
    payload in the same shape the SSTVEncode node produces."""
    img_path = tmp_path / "input.png"
    wav_path = tmp_path / "output.wav"
    Image.fromarray(make_base_image()).convert("RGB").save(img_path, format="PNG")
    nSSTV.encode(
        image=str(img_path),
        wav_out=str(wav_path),
        mode="Martin M1",
        sample_rate=48000,
        amplitude=0.8,
    )
    decoder = torchcodec.decoders.AudioDecoder(str(wav_path))
    samples = decoder.get_all_samples()
    return {"waveform": samples.data, "sample_rate": samples.sample_rate}


# ---------------------------------------------------------------------------
# Node definition tests
# ---------------------------------------------------------------------------


class TestSSTVNodeDefinitions:
    def test_encode_input_types(self):
        assert SSTVEncode.INPUT_TYPES() == {
            "required": {"images": ("IMAGE", {"forceInput": True})},
            "optional": {
                "options": ("SSTV_OPTIONS", {"forceInput": True}),
                "custom_mode": ("SSTV_MODE", {"forceInput": True}),
            },
        }

    def test_decode_input_types(self):
        assert SSTVDecode.INPUT_TYPES() == {
            "required": {
                "sstv_audio": (
                    "AUDIO",
                    {
                        "forceInput": True,
                    },
                )
            },
            "optional": {
                "options": ("SSTV_OPTIONS", {"forceInput": True}),
                "custom_mode": ("SSTV_MODE", {"forceInput": True}),
            },
        }

    def test_encode_return_types(self):
        assert SSTVEncode.RETURN_TYPES == ("AUDIO",)
        assert SSTVEncode.RETURN_NAMES == ("encoded_audio",)

    def test_decode_return_types(self):
        assert SSTVDecode.RETURN_TYPES == ("IMAGE",)
        assert SSTVDecode.RETURN_NAMES == ("image",)

    def test_node_class_mappings(self):
        expected = {
            "SSTVEncode",
            "SSTVDecode",
            "SSTVEncodeOptions",
            "SSTVDecodeOptions",
            "SSTVCustomMode",
            "SSTVColorChannel",
        }
        assert set(sstv.NODE_CLASS_MAPPINGS) == expected
        assert set(sstv.NODE_DISPLAY_NAME_MAPPINGS) == expected


# ---------------------------------------------------------------------------
# New node (SSTVCustomMode / SSTVColorChannel) definition tests
# ---------------------------------------------------------------------------


class TestSSTVNewNodeDefinitions:
    def test_sstv_custom_mode_input_types(self):
        input_types = SSTVCustomMode.INPUT_TYPES()
        assert "mode_name" in input_types["required"]
        assert {
            "vis_code",
            "width",
            "height",
            "color",
            "pixel_seconds",
            "line_seconds",
            "sync_seconds",
            "porch_seconds",
            "sync_offset",
            "leadin_seconds",
            "rows_per_line",
            "color_channels",
            "color_channels_odd",
            "color_name",
            "override_offset",
        } <= set(input_types["optional"])

    def test_sstv_color_channel_input_types(self):
        input_types = SSTVColorChannel.INPUT_TYPES()
        assert set(input_types["required"]) == {"color_band", "start_offset", "duration"}
        assert set(input_types["optional"]) == {"previous_channel"}

    def test_sstv_color_channel_execute(self):
        node = SSTVColorChannel()
        result = node.execute("R", 0.006, 0.160)
        assert result[0] == (("R", 0.006, 0.16),)

    def test_sstv_color_channel_execute_with_previous(self):
        node = SSTVColorChannel()
        previous = (("R", 0.006, 0.160),)
        result = node.execute("G", 0.006, 0.160, previous_channel=previous)
        channels = result[0]
        assert len(channels) == 2
        assert channels[0] == ("R", 0.006, 0.160)
        assert channels[1][0] == "G"
        assert channels[1][1] == pytest.approx(0.006 + 0.006 + 0.160)
        assert channels[1][2] == 0.160


# ---------------------------------------------------------------------------
# SSTVEncodeOptions / SSTVDecodeOptions tests
# ---------------------------------------------------------------------------


class TestSSTVEncodeOptionsNode:
    def test_defaults(self):
        node = SSTVEncodeOptions()
        result = node.execute("Martin M1", 48000, 0.80, "", "Watermark", 1.00, "Pad", 4)
        assert result == (
            {
                "mode": "Martin M1",
                "sample_rate": 48000,
                "amplitude": 0.8,
                "callsign": "",
                "callsign_position": "watermark",
                "callsign_opacity": 1.0,
                "image_fit": "contain",
                "oversample": 4,
            },
            {},
        )

    def test_image_fit_choices_match_source_contract(self):
        choices = SSTVEncodeOptions.INPUT_TYPES()["required"]["image_fit"][0]
        assert choices == ["Pad", "Crop", "Stretch"]

    @pytest.mark.parametrize(
        "image_fit,expected",
        [("Pad", "contain"), ("Crop", "cover"), ("Stretch", "stretch")],
    )
    def test_image_fit_mapping(self, image_fit, expected):
        node = SSTVEncodeOptions()
        result = node.execute("Martin M1", 48000, 0.80, "", "Watermark", 1.00, image_fit, 4)
        assert result[0]["image_fit"] == expected

    @pytest.mark.parametrize(
        "callsign_position,expected",
        [
            ("Watermark", "watermark"),
            ("Stamp", "stamp"),
            ("Header", "header"),
            ("Footer", "footer"),
            ("Upper-Right Corner", "ur"),
            ("Lower-Left Corner", "ll"),
        ],
    )
    def test_callsign_position_mapping(self, callsign_position, expected):
        node = SSTVEncodeOptions()
        result = node.execute("Martin M1", 48000, 0.80, "", callsign_position, 1.00, "Pad", 4)
        assert result[0]["callsign_position"] == expected

    def test_accepts_every_mode(self):
        node = SSTVEncodeOptions()
        modes = SSTVEncodeOptions.INPUT_TYPES()["required"]["mode"][0]
        for mode in modes:
            custom_mode = {"name": "Martin M1"} if mode == "Custom" else None
            result = node.execute(mode, 48000, 0.80, "", "Watermark", 1.00, "Pad", 4, custom_mode)
            expected_mode = custom_mode["name"] if mode == "Custom" else mode
            assert result[0]["mode"] == expected_mode


class TestSSTVDecodeOptionsNode:
    def test_defaults(self):
        node = SSTVDecodeOptions()
        result = node.execute("Raw", True, "Light", False, "None")
        assert result == (
            {
                "output_mode": "raw",
                "auto_levels": True,
                "denoise": "light",
                "diagnostics": False,
                "forced_mode_name": None,
            },
            {},
        )

    @pytest.mark.parametrize("output_mode", ["Raw", "Polaroid", "Spectrogram", "Stack", "All"])
    def test_output_mode_is_lowercased(self, output_mode):
        node = SSTVDecodeOptions()
        result = node.execute(output_mode, True, "Light", False, "None")
        assert result[0]["output_mode"] == output_mode.lower()

    @pytest.mark.parametrize("denoise", ["Off", "Light", "Medium", "Strong"])
    def test_denoise_is_lowercased(self, denoise):
        node = SSTVDecodeOptions()
        result = node.execute("Raw", True, denoise, False, "None")
        assert result[0]["denoise"] == denoise.lower()

    def test_diagnostics_reflects_flag(self):
        node = SSTVDecodeOptions()
        result = node.execute("Raw", True, "Light", True, "None")
        assert result[0]["diagnostics"] is True

    def test_force_mode_custom_uses_custom_mode_name(self):
        node = SSTVDecodeOptions()
        result = node.execute("Raw", True, "Light", False, "Custom", {"name": "Martin M1"})
        assert result[0]["forced_mode_name"] == "Martin M1"


# ---------------------------------------------------------------------------
# SSTVDecode node tests
# ---------------------------------------------------------------------------


class TestSSTVDecodeNode:
    def test_decode_produces_image(self, tmp_path):
        audio = make_encoded_audio(tmp_path)
        node = SSTVDecode()
        out = node.execute(audio, None)
        assert isinstance(out, tuple)
        assert len(out) == 1
        img = out[0]
        assert torch.is_tensor(img)
        assert img.dim() == 4
        assert img.shape[0] == 1
        assert img.shape[-1] == 3
        assert img.dtype == torch.float32
        assert img.min() >= 0.0
        assert img.max() <= 1.0
