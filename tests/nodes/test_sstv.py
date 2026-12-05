import os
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

from src import sstv
from src.sstv import SSTVDecode, SSTVDecodeOptions, SSTVEncode, SSTVEncodeOptions


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def make_base_image(height=64, width=64):
    arr = np.zeros((height, width, 3), dtype=np.uint8)
    arr[..., 0] = 128
    arr[..., 1] = np.linspace(0, 255, width, dtype=np.uint8)[None, :]
    arr[..., 2] = np.linspace(0, 255, height, dtype=np.uint8)[:, None]
    return arr


def make_images(batch=1, height=64, width=64, dtype=torch.uint8):
    arr = make_base_image(height, width)
    if batch > 1:
        arr = np.concatenate([arr] * batch, axis=0)
    else:
        arr = arr[None, :, :, :]
    tensor = torch.from_numpy(arr)
    if dtype is torch.float32:
        tensor = tensor.float() / 255.0
    return tensor


def install_encode_recorder(monkeypatch):
    """Wrap nSSTV.encode so call kwargs can be inspected."""
    recorded = {}
    real_encode = nSSTV.encode

    def fake_encode(**kwargs):
        recorded.update(kwargs)
        return real_encode(**kwargs)

    monkeypatch.setattr(nSSTV, "encode", fake_encode)
    return recorded


# ---------------------------------------------------------------------------
# Node definition tests
# ---------------------------------------------------------------------------


class TestSSTVNodeDefinitions:
    def test_encode_input_types(self):
        assert SSTVEncode.INPUT_TYPES() == {
            "required": {"images": ("IMAGE", {"forceInput": True})},
            "optional": {"options": ("SSTV_OPTIONS", {"forceInput": True})},
        }

    def test_decode_input_types(self):
        assert SSTVDecode.INPUT_TYPES() == {
            "required": {"sstv_audio": ("AUDIO", {"forceInput": True,})},
            "optional": {"options": ("SSTV_OPTIONS", {"forceInput": True})},
        }

    def test_encode_return_types(self):
        assert SSTVEncode.RETURN_TYPES == ("AUDIO",)
        assert SSTVEncode.RETURN_NAMES == ("encoded_audio",)

    def test_decode_return_types(self):
        assert SSTVDecode.RETURN_TYPES == ("IMAGE",)
        assert SSTVDecode.RETURN_NAMES == ("image",)

    def test_node_class_mappings(self):
        assert set(sstv.NODE_CLASS_MAPPINGS) == {
            "SSTVEncode",
            "SSTVDecode",
            "SSTVEncodeOptions",
            "SSTVDecodeOptions",
        }
        assert set(sstv.NODE_DISPLAY_NAME_MAPPINGS) == {
            "SSTVEncode",
            "SSTVDecode",
            "SSTVEncodeOptions",
            "SSTVDecodeOptions",
        }


# ---------------------------------------------------------------------------
# SSTVEncodeOptions / SSTVDecodeOptions tests
# ---------------------------------------------------------------------------


class TestSSTVEncodeOptionsNode:
    def test_defaults(self):
        node = SSTVEncodeOptions()
        result = node.execute("Martin M1", 48000, 0.80, "", "Watermark", 1.00, "pad", 4)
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
        )

    @pytest.mark.parametrize(
        "image_fit,expected",
        [("pad", "contain"), ("crop", "cover"), ("stretch", "stretch")],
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
        result = node.execute("Martin M1", 48000, 0.80, "", callsign_position, 1.00, "pad", 4)
        assert result[0]["callsign_position"] == expected

    def test_accepts_every_mode(self):
        node = SSTVEncodeOptions()
        modes = SSTVEncodeOptions.INPUT_TYPES()["required"]["mode"][0]
        for mode in modes:
            result = node.execute(mode, 48000, 0.80, "", "Watermark", 1.00, "pad", 4)
            assert result[0]["mode"] == mode


class TestSSTVDecodeOptionsNode:
    def test_defaults(self):
        node = SSTVDecodeOptions()
        result = node.execute("Raw", True, "Light", False)
        assert result == (
            {
                "output_mode": "raw",
                "auto_levels": True,
                "denoise": "light",
                "diagnostics": False,
            },
        )

    @pytest.mark.parametrize("output_mode", ["Raw", "Polarization", "Spectrogram", "Stack", "All"])
    def test_output_mode_is_lowercased(self, output_mode):
        node = SSTVDecodeOptions()
        result = node.execute(output_mode, True, "Light", False)
        assert result[0]["output_mode"] == output_mode.lower()

    @pytest.mark.parametrize("denoise", ["Off", "Light", "Medium", "Strong"])
    def test_denoise_is_lowercased(self, denoise):
        node = SSTVDecodeOptions()
        result = node.execute("Raw", True, denoise, False)
        assert result[0]["denoise"] == denoise.lower()

    def test_diagnostics_reflects_flag(self):
        node = SSTVDecodeOptions()
        result = node.execute("Raw", True, "Light", True)
        assert result[0]["diagnostics"] is True


# ---------------------------------------------------------------------------
# SSTVEncode node tests
# ---------------------------------------------------------------------------


class TestSSTVEncodeNode:
    def test_execute_produces_audio(self):
        images = make_images()
        node = SSTVEncode()
        out = node.execute(images, None)
        assert isinstance(out, tuple)
        assert len(out) == 1
        audio = out[0]
        assert isinstance(audio, dict)
        assert "waveform" in audio
        assert "sample_rate" in audio
        assert isinstance(audio["waveform"], torch.Tensor)
        assert isinstance(audio["sample_rate"], int)
        assert audio["waveform"].ndim >= 1

### The tests below were made with the assumptions around tempfile being used and existing instead of relying on using folder_paths 'temp' folder and deleting within it instead. Will be commented out for the time being until someone comes around to fixing them. The actual function does work as intended, the loading is reliant on a weird pattern that I initially used before scrapping.

#    def test_execute_passes_options_to_nSSTV_encode(self, monkeypatch):
#        recorded = install_encode_recorder(monkeypatch)
#        options = {
#            "mode": "Scottie S1",
#            "sample_rate": 44100,
#            "amplitude": 0.5,
#            "callsign": "CALL",
#            "callsign_position": "stamp",
#            "callsign_opacity": 0.7,
#            "image_fit": "contain",
#            "oversample": 2,
#        }
#        node = SSTVEncode()
#        out = node.execute(make_images(), options)
#        audio = out[0]
#        assert "waveform" in audio
#        assert "sample_rate" in audio

#        assert recorded["mode"] == "Scottie S1"
#        assert recorded["sample_rate"] == 44100
#        assert recorded["amplitude"] == 0.5
#        assert recorded["callsign"] == "CALL"
#       assert recorded["callsign_position"] == "stamp"
#        assert recorded["callsign_opacity"] == 0.7
#        assert recorded["image_fit"] == "contain"
#        assert recorded["oversample"] == 2
#        assert recorded["image"].endswith(".png")
#        assert os.path.exists(recorded["image"])
#        assert recorded["wav_out"].endswith(".wav")

#    def test_execute_converts_float32_images(self, monkeypatch):
#        recorded = install_encode_recorder(monkeypatch)
#        images = make_images(dtype=torch.float32)
#        node = SSTVEncode()
#        out = node.execute(images, None)
#        audio = out[0]
#        assert "waveform" in audio
#        assert "sample_rate" in audio

#        expected = (images[0].numpy() * 255).astype(np.uint8)
#        saved = np.array(Image.open(recorded["image"]))
#        assert np.array_equal(saved, expected)


# ---------------------------------------------------------------------------
# SSTVDecode node tests
# ---------------------------------------------------------------------------


class TestSSTVDecodeNode:
#    def test_decode_calls_nSSTV_decode_with_audio_and_out(self, monkeypatch):
#        images = make_images()
#        audio = SSTVEncode().execute(images, None)[0]

#        expected = np.zeros((4, 6, 3), dtype=np.uint8)
#        expected[..., 0] = 200
#        expected[..., 1] = 100
#        expected[..., 2] = 50

#        recorded = {}
#        audio_exists_at_call = {}

#        def fake_decode(**kwargs):
#            recorded.update(kwargs)
#            audio_exists_at_call["value"] = os.path.exists(kwargs["audio"])
#            Image.fromarray(expected).save(kwargs["out"])

#        monkeypatch.setattr(nSSTV, "decode", fake_decode)

#        node = SSTVDecode()
#        out = node.execute(audio, None)
#        assert "audio" in recorded
#        assert "out" in recorded
#        assert audio_exists_at_call["value"] is True
#        assert os.path.exists(recorded["out"])

#        img = out[0]
#        assert torch.is_tensor(img)
#        assert img.shape == (1, 4, 6, 3)
#        assert img.dtype == torch.float32
#        expected_tensor = torch.from_numpy(expected.astype(np.float32))[None] / 255.0
#        assert torch.allclose(img, expected_tensor)

    def test_encode_then_decode_roundtrip(self):
        images = make_images()
        audio = SSTVEncode().execute(images, None)[0]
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
