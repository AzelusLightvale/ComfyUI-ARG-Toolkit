# ComfyUI ARG Toolkit

A collection of ComfyUI nodes meant mostly for doing cryptography, steganography, encryption, decryption, and everything needed to both make and solve ARGs (Alternative Reality Games) and secret messages hidden within text or images (and hopefully audio) without ever leaving ComfyUI.

Might also double as a poor man's cryptanalysis and steganography lab if absolutely necessary.

## Quickstart

1. Install [ComfyUI](https://docs.comfy.org/get_started).
2. Install [ComfyUI-Manager](https://github.com/Comfy-Org/ComfyUI-Manager) through the [official method](https://github.com/Comfy-Org/ComfyUI/blob/master/docs/installation.md#comfyui-manager) or manually installing it by cloning the ComfyUI-Manager repository.
3. Look up this extension in ComfyUI-Manager. This should be available under the name "ComfyUI ARG Toolkit". If you are installing manually, clone this repository under `ComfyUI/custom_nodes` and install its requirements into the Python environment you use to run ComfyUI.
4. Restart ComfyUI (and refresh your browser if you use the browser as the client).
5. Enjoy :)

## Features

- Classic ciphers and cryptography techniques (Caesar, Playfair, Vigénere, Foursquare,...) - currently powered by [`secretpy`](https://github.com/tigertv/secretpy).
- Image steganography and invisible watermarking tools - currently powered by [`stegano`](https://github.com/cedricbonhomme/Stegano) and [`invisible-watermark`](https://github.com/ShieldMnt/invisible-watermark/).
- Bitwise operators and string converters for use with other ciphers.
- Bytes-like datatype and encoders/decoders for many nodes in the node pack.
- Error correction codes for more robust operations - currently powered by [`reedsolo`](https://github.com/tomerfiliba-org/reedsolomon)
- Multi-language Morse code encoder and decoder.
- Spectrogram to audio and vice versa.
- Modern cryptographic encryption tools and functions - currently powered by [`cryptography`](https://github.com/pyca/cryptography).
- (Beta) SSTV encoding and decoding, with (currently) partial custom format supports - currently powered by [`nSSTV`](https://github.com/wambo3/nSSTV)
- (Beta) A general rotor machine implementation that can support Enigma and similar formats
- (Planned) Historical encoding and encrypting formats (Kansas City System, SNOW, ~~SSTV~~,...) made user-friendly and available through a node interface.
- (Planned) Audio spectrogram analysis tools.
- (Planned) ML-integrated steganography models.

## Testing methodology

Since this project started as an amateur project, the test files only cover the functions and most common use cases, not the edge cases or any automated testing yet. Many of the tests done are manual functionality tests done on ComfyUI and not unit tests. This can and will change on future releases to add more tests, including workflow tests and examples.

## AI Use Disclosure and Disclaimer

Many of the nodes in this project were made with help of generative AI tools like LLM agents (through Cline) and direct questioning and prompting without agentic access manually. This includes unit tests, documentations, and certain nodes and features. I am not inherently against AI use in coding, and every major changes and code pieces in this project all have human reviews on what they are doing. This project is not something that I can do by myself without help, and especially in any reasonable amount of time without AI assistance cutting down the major code works. If you want to take on similar projects by yourself without AI use, feel free to do so.

## Other information

### Related projects

If you like the idea behind this node pack, want to explore cryptography, steganography, ARGs, and more, please visit these projects and sites:

- [Ciphereditor](https://github.com/wierkstudio/ciphereditor) - Basically what this is doing, but more formalized and not a custom node pack sitting on top of an AI image generation platform.
- [CyberChef](https://github.com/gchq/CyberChef) - The Cyber Swiss Army Knife, and for a good reason.
- [cryptii](https://github.com/Cryptii/Cryptii) [(Official link)](https://cryptii.com/) - One of the more modern cryptography encrypt/decrypt sites out there.
- [CrypTool](https://www.cryptool.org/en/) - A good place to learn more about everything cryptography. [CrypTool2](https://www.cryptool.org/en/ct2/) is probably one of the accidental inspiration for this project as well.
- [dCode.fr](https://www.dcode.fr/en) - The original and most well known site for all things related to solving math, cryptography, and ARGs as they basically contain the most amount of tools out there.
- [Game Detectives](https://gamedetectives.net/) - A quite useful site to learn about how ARGs work and get standalone tools for learning and solving ARGs. Unfortunately, many of the tools listed on the [ARG Toolbox](https://wiki.gamedetectives.net/index.php?title=ARG_Toolbox) are dead and either requires the Wayback Machine or finding a sketchy alternative.

### Companion node packs

- [ComfyUI-Custom-Scripts](https://github.com/pythongosssss/ComfyUI-Custom-Scripts) - Provides a lot of useful features and nodes in general for ComfyUI, though the main standout feature (Show Text) is now less useful thanks to newer releases of ComfyUI utilizing Preview as String.
- [ComfyUI-Crystools](https://github.com/crystian/ComfyUI-Crystools) - System monitor extension for ComfyUI. Useful to check system status when running certain nodes that has the capability to freeze the workflow for long periods of time.
- [ComfyUI_Invisible_Watermark](https://github.com/web3nomad/ComfyUI_Invisible_Watermark) - The main reason I even started this project in the first place, for making an "invisible watermark" node that left such a frankly terrible impression on me that I decided to make my own.
- [ComfyLiterals](https://github.com/M1kep/ComfyLiterals) - Optional custom nodes for use with these nodes to provide or bypass certain limitations of ComfyUI widgets.

## License

This project is licensed under the GNU General Public License 3.0 (GPLv3). Additional libraries upstream of this project follow their own open-source licenses.
See the LICENSE file for full license details.
