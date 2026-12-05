"""Utilities for use with the ARG Toolkit"""

import os
import base64
import ast
import logging

logger = logging.getLogger(__name__)

# The Random(pRNG) set of Utilities


class SystemRandom:
    CATEGORY = "ARG Toolkit/Utilities/Random"
    DESCRIPTION = "Generates a random number of bytes using os.urandom. Required for use with the Cryptography nodes when security is a must."

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "byte_num": (
                    "INT",
                    {
                        "default": 12,
                        "min": 1,
                        "step": 1,
                    },
                ),
            }
        }

    RETURN_TYPES = ("BYTESLIKE",)
    RETURN_NAMES = ("rand_value",)
    FUNCTION = "SystemRandom"

    @classmethod
    def IS_CHANGED(self):
        return float("NaN")  # Due to the nature of os.urandom(), it will always change, to the point of unreproducible. Therefore, this only makes sense for it. Unfortunately, also due to the nature of it, this node will cause massively unoptimized workflows in large workflows as it forces reprocessing on everything.

    def SystemRandom(self, byte_num):
        return (os.urandom(byte_num),)


# The converter category of Utilities.


class ConverterNodes:
    def __init__(self):
        pass

    CATEGORY = "ARG Toolkit/Utilities/Converter"

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "text": (
                    "STRING",
                    {
                        "default": "Hello World!",
                        "multiline": True,
                        "placeholder": "Type your message here...",
                    },
                ),
                "encoding_format": (
                    [
                        "utf-8",
                        "utf-16",
                        "utf-32",
                        "ascii",
                        "latin-1",
                        "cp1252",
                        "utf-8-sig",
                        "Other",
                    ],
                    {
                        "tooltip": "The encoding format available for text, may yield different results when converting.",
                    },
                ),
            },
            "optional": {
                "other_encoding_format": (
                    "STRING",
                    {
                        "default": "",
                        "multiline": False,
                        "tooltip": 'If, for some reason, your chosen encoding format is not available in the dropdown, select "Other" in encoding_format and type in your encoding format here. Supports all format written in Python\'s `encoding` module.',
                    },
                )
            },
        }

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("converted_txt",)
    FUNCTION = "execute"

    def encoding_selector(self, encoding_format, other_encoding_format):
        if encoding_format == "Other":
            encoding_format = other_encoding_format
        return encoding_format


class String2Binary(ConverterNodes):
    def execute(self, text, encoding_format, other_encoding_format):
        return (" ".join(format(c, "08b") for c in bytearray(text, self.encoding_selector(encoding_format, other_encoding_format))),)


class Binary2String(ConverterNodes):
    def execute(self, text, encoding_format, other_encoding_format):
        cleaned = text.replace(" ", "").replace("\n", "")
        if len(cleaned) % 8 != 0:
            raise ValueError("Binary string length must be a multiple of 8")
        if any(c not in "01" for c in cleaned):
            raise ValueError("Binary input must contain only 0 and 1")
        byte_data = bytes(int(cleaned[i : i + 8], 2) for i in range(0, len(cleaned), 8))
        return (byte_data.decode(self.encoding_selector(encoding_format, other_encoding_format)),)


class String2Hex(ConverterNodes):
    def execute(self, text, encoding_format, other_encoding_format):
        return (text.encode(self.encoding_selector(encoding_format, other_encoding_format)).hex(),)


class Hex2String(ConverterNodes):
    def execute(self, text, encoding_format, other_encoding_format):
        return (bytes.fromhex(text.replace("0x", "").replace(" ", "")).decode(self.encoding_selector(encoding_format, other_encoding_format)),)


class String2Base64(ConverterNodes):
    def execute(self, text, encoding_format, other_encoding_format):
        return (base64.b64encode(text.encode(self.encoding_selector(encoding_format, other_encoding_format))).decode("ascii"),)


class Base642String(ConverterNodes):
    def execute(self, text, encoding_format, other_encoding_format):
        return (base64.b64decode(text.encode("ascii")).decode(self.encoding_selector(encoding_format, other_encoding_format)),)


# The Bitwise category of Utilities.


class BitwiseNodes:
    def __init__(self):
        pass

    CATEGORY = "ARG Toolkit/Utilities/Bitwise"

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "text_1": (
                    "STRING",
                    {
                        "default": "Hello World!",
                        "multiline": True,
                        "placeholder": "Type your message here...",
                        "tooltip": "The main string to compare against. Accepts format defined in `datatype`",
                    },
                ),
                "text_2": (
                    "STRING",
                    {
                        "default": "Hello World!",
                        "multiline": True,
                        "placeholder": "Type your message here...",
                        "tooltip": "The secondary string to compare against. Accepts format defined in `datatype`. Will be ignored in bitwise NOT operations.",
                    },
                ),
                "datatype": (["String", "Hexadecimal", "Base64", "Integer", "Binary"], {"default": "Binary", "tooltip": "The datatype that the two texts is assumed to be for comparison purpose. Will also output the final output based on the chosen datatype as well."}),
                "encoding_format": (
                    [
                        "utf-8",
                        "utf-16",
                        "utf-32",
                        "ascii",
                        "latin-1",
                        "cp1252",
                        "utf-8-sig",
                        "Other",
                    ],
                    {
                        "tooltip": "The encoding format available for text, may yield different results when converting.",
                    },
                ),
            },
            "optional": {
                "other_encoding_format": (
                    "STRING",
                    {
                        "default": "",
                        "multiline": False,
                        "tooltip": 'If, for some reason, your chosen encoding format is not available in the dropdown, select "Other" in encoding_format and type in your encoding format here. Supports all format written in Python\'s `encoding` module.',
                    },
                )
            },
        }

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("bitwise_txt",)
    FUNCTION = "execute"

    def encoding_selector(self, encoding_format, other_encoding_format):
        if encoding_format == "Other":
            encoding_format = other_encoding_format
        return encoding_format

    def detect_and_parse(self, text: str, datatype, encoding_format, other_encoding_format=None):
        text = text.strip()

        if datatype == "Binary":
            cleaned = text[2:] if text.startswith("0b") else text
            cleaned = cleaned.zfill(((len(cleaned) + 7) // 8) * 8)
            return bytes(int(cleaned[i : i + 8], 2) for i in range(0, len(cleaned), 8)), "Binary"

        elif datatype == "Integer":
            val = int(text)
            length = max(1, (val.bit_length() + 7) // 8)
            return val.to_bytes(length, "big"), "Integer"

        elif datatype == "Hexadecimal":
            cleaned = text.replace("0x", "").replace(" ", "")
            if len(cleaned) % 2 != 0:
                cleaned = "0" + cleaned
            return bytes.fromhex(cleaned), "Hexadecimal"

        elif datatype == "Base64":
            return base64.b64decode(text), "Base64"

        elif datatype == "String":
            encoding = self.encoding_selector(encoding_format, other_encoding_format)
            return text.encode(encoding), "String"

        else:
            raise ValueError(f"Unsupported datatype: {datatype}")

    def operate(self, text_1: str, text_2: str, datatype, encoding_format, func, other_encoding_format=None):
        b1, return_fmt = self.detect_and_parse(text=text_1, datatype=datatype, encoding_format=encoding_format, other_encoding_format=other_encoding_format)

        if text_2 != "":
            b2, _ = self.detect_and_parse(text=text_2, datatype=datatype, encoding_format=encoding_format, other_encoding_format=other_encoding_format)
            # Ensure same length for operations that need it
            if len(b1) != len(b2):
                raise ValueError("Inputs must be same length for bitwise operations")
            result = func(b1, b2)
        else:
            result = func(b1)

        return result, return_fmt

    def format_output(self, data, output_format, encoding_format, other_encoding_format=None):
        # Alias the category names used by detect_and_parse with the legacy output-format
        # identifiers (e.g., "Hexadecimal" / "Integer" from INPUT_TYPES).
        normalized = {"Hexadecimal": "Hex", "Integer": "Int"}.get(output_format, output_format)
        if normalized == "Binary":
            return " ".join(format(b, "08b") for b in data)
        elif normalized == "Hex":
            return data.hex()
        elif normalized == "Base64":
            return base64.b64encode(data).decode()
        elif normalized == "Int":
            return str(int.from_bytes(data, "big"))
        elif normalized == "String":
            return data.decode(self.encoding_selector(encoding_format, other_encoding_format))
        else:
            raise ValueError(f"Unknown output format {output_format}")


class BitwiseAND(BitwiseNodes):
    def execute(self, text_1, text_2, encoding_format, other_encoding_format):
        result_bytes, input_format = self.operate(
            text_1,
            text_2,
            encoding_format,
            other_encoding_format,
            func=lambda b1, b2: bytes(x & y for x, y in zip(b1, b2)),
        )
        return (self.format_output(result_bytes, input_format, encoding_format, other_encoding_format),)


class BitwiseOR(BitwiseNodes):
    def execute(self, text_1, text_2, encoding_format, other_encoding_format):
        result_bytes, input_format = self.operate(
            text_1,
            text_2,
            encoding_format,
            other_encoding_format,
            func=lambda b1, b2: bytes(x | y for x, y in zip(b1, b2)),
        )
        return (self.format_output(result_bytes, input_format, encoding_format, other_encoding_format),)


class BitwiseNOT(BitwiseNodes):
    @classmethod
    def INPUT_TYPES(cls):
        class_input = super().INPUT_TYPES()
        del class_input["required"]["text_2"]
        class_input["required"]["text"] = class_input["required"].pop("text_1")
        return class_input

    def execute(self, text, encoding_format, other_encoding_format):
        result_bytes, input_format = self.operate(
            text,
            "",
            encoding_format,
            other_encoding_format,
            func=lambda b1: bytes((~x & 0xFF) for x in b1),
        )
        return (self.format_output(result_bytes, input_format, encoding_format, other_encoding_format),)


class BitwiseXOR(BitwiseNodes):
    def execute(self, text_1, text_2, encoding_format, other_encoding_format):
        result_bytes, input_format = self.operate(
            text_1,
            text_2,
            encoding_format,
            other_encoding_format,
            func=lambda b1, b2: bytes(x ^ y for x, y in zip(b1, b2)),
        )
        return (self.format_output(result_bytes, input_format, encoding_format, other_encoding_format),)


class BitwiseLS(BitwiseNodes):
    def execute(self, text_1, text_2, encoding_format, other_encoding_format):
        result_bytes, input_format = self.operate(
            text_1,
            text_2,
            encoding_format,
            other_encoding_format,
            func=lambda b1, b2: bytes(x << y for x, y in zip(b1, b2)),
        )
        return (self.format_output(result_bytes, input_format, encoding_format, other_encoding_format),)


class BitwiseRS(BitwiseNodes):
    def execute(self, text_1, text_2, encoding_format, other_encoding_format):
        result_bytes, input_format = self.operate(
            text_1,
            text_2,
            encoding_format,
            other_encoding_format,
            func=lambda b1, b2: bytes(x >> y for x, y in zip(b1, b2)),
        )
        return (self.format_output(result_bytes, input_format, encoding_format, other_encoding_format),)


class StringLooper:
    CATEGORY = "ARG Toolkit/Utilities/Padding"

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "text": (
                    "STRING",
                    {
                        "default": "Hello World!",
                        "multiline": True,
                        "placeholder": "Type your message here...",
                    },
                ),
                "loops": (
                    "INT",
                    {
                        "min": 1,
                        "step": 1,
                        "default": 3,
                        "tooltip": "The number of times to repeat the string given",
                    },
                ),
            }
        }

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("looped_text",)
    FUNCTION = "Looper"

    def Looper(self, text: str, loops: int):
        return (text * loops,)


class ByteslikeEncode:
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "text": ("STRING", {"multiline": True, "default": "Hello World!", "placeholder": "Type your message here..."}),
                "encoding": (["Hexadecimal", "Base64", "UTF-8", "Binary", "Raw Bytes"], {"default": "UTF-8", "tooltip": "The type of data to be encoded into bytes."}),
            },
            "optional": {},
            "hidden": {
                "unique_id": "UNIQUE_ID",
            },
        }

    RETURN_TYPES = ("BYTESLIKE",)
    FUNCTION = "execute"
    CATEGORY = "ARG Toolkit/Utilities/Converters"

    def execute(self, text, encoding, unique_id):
        if not isinstance(text, str):
            raise TypeError("Input must be a string")

        try:
            match encoding:
                case "Hexadecimal":
                    cleaned = text.strip().replace(" ", "").replace("\n", "")
                    data = bytes.fromhex(cleaned)
                case "Base64":
                    cleaned = text.strip()
                    data = base64.b64decode(cleaned, validate=True)
                case "Binary":
                    cleaned = text.replace(" ", "").replace("\n", "")
                    data = bytes(int(cleaned[i : i + 8], 2) for i in range(0, len(cleaned), 8))
                case "UTF-8":
                    data = text.encode("utf-8")
                case "Raw Bytes":
                    data = ast.literal_eval(text)
                    if not isinstance(data, bytes):
                        raise ValueError("Input for 'Raw Bytes' must evaluate to a bytes object (e.g., b'text').")
                case _:
                    raise ValueError(f"Invalid encoding method used: {encoding}.")
        except (ValueError, TypeError, UnicodeDecodeError) as err:
            logger.warning('Bytes-like Object Encode at node ID %s has failed to encode the string given under the mode of "%s" with %s. Falling back to raw string bytes.', unique_id, encoding, err)
            data = text.encode("utf-8")
        return (data,)


class ByteslikeDecode:
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {"data": ("BYTESLIKE", {}), "encoding": (["Hexadecimal", "Base64", "UTF-8", "Binary", "Raw Bytes"], {"default": "UTF-8", "tooltip": "The type of data the bytes will be decoded to."})},
            "optional": {},
            "hidden": {
                "unique_id": "UNIQUE_ID",
            },
        }

    RETURN_TYPES = ("STRING",)
    FUNCTION = "execute"
    CATEGORY = "ARG Toolkit/Utilities/Converters"

    def execute(self, data, encoding, unique_id):
        if not isinstance(data, (bytes, bytearray)):
            raise TypeError("Expected bytes-like objects. Got a different datatype from `BYTESLIKE`")

        match encoding:
            case "Hexadecimal":
                return (data.hex(),)
            case "Base64":
                return (base64.b64encode(data).decode("utf-8"),)
            case "UTF-8":
                try:
                    return (data.decode("utf-8"),)
                except UnicodeDecodeError:
                    logger.warning("Bytes-like Object Decode at node %s has failed to decode object using UTF-8. Replacing characters that cannot be decoded with hex values.", unique_id)
                    return (data.decode("utf-8", errors="backslashreplace"),)
            case "Binary":
                return ("".join(f"{byte:08b}" for byte in data),)
            case "Raw Bytes":
                return (repr(data),)
            case _:
                raise ValueError(f"Invalid encoding method used: {encoding}.")


# Bit counting node, meant for use with AES, but can be used with anything of the byteslike type.
class BitsCounter:
    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"text": ("BYTESLIKE",)}}

    RETURN_TYPES = ("STRING",)
    FUNCTION = "execute"
    CATEGORY = "ARG Toolkit/Utilities"

    def execute(self, text: bytes):
        return (len(text) * 8,)


# A dictionary that contains all nodes you want to export with their names
# NOTE: names should be globally unique
NODE_CLASS_MAPPINGS = {
    "SystemRandom": SystemRandom,
    "String2Binary": String2Binary,
    "Binary2String": Binary2String,
    "String2Hex": String2Hex,
    "Hex2String": Hex2String,
    "String2Base64": String2Base64,
    "Base642String": Base642String,
    "BitwiseAND": BitwiseAND,
    "BitwiseOR": BitwiseOR,
    "BitwiseNOT": BitwiseNOT,
    "BitwiseXOR": BitwiseXOR,
    "BitwiseLS": BitwiseLS,
    "BitwiseRS": BitwiseRS,
    "StringLooper": StringLooper,
    "ByteslikeEncode": ByteslikeEncode,
    "ByteslikeDecode": ByteslikeDecode,
    "BitsCounter": BitsCounter,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "SystemRandom": "Random Nonce Generator",
    "String2Binary": "String to Binary Converter",
    "Binary2String": "Binary to String Converter",
    "String2Hex": "String to Hexadecimal Converter",
    "Hex2String": "Hexadecimal to String Converter",
    "String2Base64": "String to Base64 Converter",
    "Base642String": "Base64 to String Converter",
    "BitwiseAND": "Bitwise AND Operator",
    "BitwiseOR": "Bitwise OR Operator",
    "BitwiseNOT": "Bitwise NOT Operator",
    "BitwiseXOR": "Bitwise XOR Operator",
    "BitwiseLS": "Bitwise Left Shift Operator",
    "BitwiseRS": "Bitwise Right Shift Operator",
    "StringLooper": "String Append Looper",
    "ByteslikeEncode": "Bytes-like Object Encode",
    "ByteslikeDecode": "Bytes-like Object Decode",
    "BitsCounter": "Bits Counter",
}
