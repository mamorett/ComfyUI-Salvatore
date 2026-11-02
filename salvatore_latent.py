"""
Salvatore Nodes - Latent
Empty latent image generation nodes.
"""
import torch
import numpy as np
import comfy.model_management


MAX_RESOLUTION = 8192


class SalvatoreEmptyLatentImageByResolution:
    """Create empty latent by explicit width and height."""
    
    def __init__(self, device="cpu"):
        self.device = device

    @classmethod
    def INPUT_TYPES(s):
        return {"required": { "width": ("INT", {"default": 512, "min": 16, "max": MAX_RESOLUTION, "step": 8}),
                              "height": ("INT", {"default": 512, "min": 16, "max": MAX_RESOLUTION, "step": 8}),
                              "batch_size": ("INT", {"default": 1, "min": 1, "max": 4096})}}
    
    RETURN_TYPES = ("LATENT", "INT", "INT",)
    RETURN_NAMES = ("latent", "width", "height",)
    FUNCTION = "generate"
    CATEGORY = "Salvatore Nodes/latent"

    def generate(self, width, height, batch_size=1):
        adj_width = width // 8
        adj_height = height // 8
        latent = torch.zeros([batch_size, 4, adj_height, adj_width])
        return ({"samples": latent}, adj_width * 8, adj_height * 8)


class SalvatoreEmptyLatentImageByRatio:
    """Create empty latent by aspect ratio and short side."""
    
    aspects = ["1:1", "6:5", "5:4", "4:3", "3:2", "16:10", "16:9", "19:9", "21:9", "43:18", "2:1", "3:1", "4:1"]
    direction = ["landscape", "portrait"]

    def __init__(self, device="cpu"):
        self.device = device

    @classmethod
    def INPUT_TYPES(s):
        return {"required": { "aspect": (s.aspects,),
                              "direction": (s.direction,),
                              "shortside": ("INT", {"default": 512, "min": 64, "max": MAX_RESOLUTION, "step": 64}),
                              "batch_size": ("INT", {"default": 1, "min": 1, "max": 64})}}
    
    RETURN_TYPES = ("LATENT", "INT", "INT",)
    RETURN_NAMES = ("latent", "width", "height",)
    FUNCTION = "generate"
    CATEGORY = "Salvatore Nodes/latent"

    def generate(self, aspect, direction, shortside, batch_size=1):
        x, y = aspect.split(':')
        x = int(x)
        y = int(y)
        ratio = x / y
        width = int(shortside * ratio)
        width = (width + 63) & (-64)
        height = shortside
        if direction == "portrait":
            width, height = height, width
        adj_width = width // 8
        adj_height = height // 8
        latent = torch.zeros([batch_size, 4, adj_height, adj_width])
        return ({"samples": latent}, adj_width * 8, adj_height * 8)


class SalvatoreEmptyLatentImageByPixels:
    """Create empty latent by aspect ratio and megapixels."""
    
    aspects = ["1:1", "5:4", "4:3", "3:2", "16:10", "16:9", "19:9", "21:9", "43:18", "2:1", "3:1", "4:1"]
    direction = ["landscape", "portrait"]

    def __init__(self, device="cpu"):
        self.device = device

    @classmethod
    def INPUT_TYPES(s):
        return {"required": { "aspect": (s.aspects,),
                              "direction": (s.direction,),
                              "megapixels": ("FLOAT", {"default": 1.0, "min": 0.01, "max": 16.0, "step": 0.01}),
                              "batch_size": ("INT", {"default": 1, "min": 1, "max": 64})}}
    
    RETURN_TYPES = ("LATENT", "INT", "INT",)
    RETURN_NAMES = ("latent", "width", "height",)
    FUNCTION = "generate"
    CATEGORY = "Salvatore Nodes/latent"

    def generate(self, aspect, direction, megapixels, batch_size=1):
        x, y = aspect.split(':')
        x = int(x)
        y = int(y)
        ratio = x / y

        total = int(megapixels * 1024 * 1024)

        width = int(np.sqrt(ratio * total))
        width = (width + 63) & (-64)
        height = int(np.sqrt(1 / ratio * total))
        height = (height + 63) & (-64)
        if direction == "portrait":
            width, height = height, width
        adj_width = width // 8
        adj_height = height // 8
        latent = torch.zeros([batch_size, 4, adj_height, adj_width])
        return ({"samples": latent}, adj_width * 8, adj_height * 8)


class SalvatoreSDXLQuickEmptyLatent:
    """Quick SDXL latent with preset resolutions."""
    
    resolution = ["1024x1024|1:1", "1152x896|9:7", "1216x832|19:13", "1344x768|7:4", "1536x640|12:5"]
    direction = ["landscape", "portrait"]

    def __init__(self, device="cpu"):
        self.device = device

    @classmethod
    def INPUT_TYPES(s):
        return {"required": { "resolution": (s.resolution,),
                              "direction": (s.direction,),
                              "batch_size": ("INT", {"default": 1, "min": 1, "max": 64})}}
    
    RETURN_TYPES = ("LATENT", "INT", "INT",)
    RETURN_NAMES = ("latent", "width", "height",)
    FUNCTION = "generate"
    CATEGORY = "Salvatore Nodes/latent"

    def generate(self, resolution, direction, batch_size=1):
        pixels = resolution.split('|')[0]
        width, height = pixels.split('x')
        width = int(width)
        height = int(height)
        if direction == "portrait":
            width, height = height, width
        adj_width = width // 8
        adj_height = height // 8
        latent = torch.zeros([batch_size, 4, adj_height, adj_width])
        return ({"samples": latent}, adj_width * 8, adj_height * 8)


class SalvatoreSDXLResolutionMultiplier:
    """Multiply existing resolution by a factor."""
    
    def __init__(self, device="cpu"):
        self.device = device

    @classmethod
    def INPUT_TYPES(s):
        return {"required": { "target_width": ("INT", {"default": 512, "min": 16, "max": MAX_RESOLUTION, "step": 8, "forceInput": True}),
                              "target_height": ("INT", {"default": 512, "min": 16, "max": MAX_RESOLUTION, "step": 8, "forceInput": True}),
                              "multiplier": ("INT", {"default": 2, "min": 1, "max": 12})}}
    
    RETURN_TYPES = ("INT", "INT",)
    RETURN_NAMES = ("width", "height",)
    FUNCTION = "multiply_res"
    CATEGORY = "Salvatore Nodes/latent"

    def multiply_res(self, target_width=1024, target_height=1024, multiplier=2):
        return (target_width * 2, target_height * 2)


class SalvatoreQwen21EmptyLatent:
    """Create empty latent for Qwen 2.1 with preset aspect ratios."""

    RAW_RATIOS = {
        "1:1":  (2048, 2048),
        "4:3":  (2400, 1792),
        "3:4":  (1792, 2400),
        "3:2":  (2528, 1696),
        "2:3":  (1696, 2528),
        "16:9": (2752, 1536),
        "9:16": (1536, 2752),
    }

    RATIOS = {
        f"{r} ({w}x{h})": (w, h)
        for r, (w, h) in RAW_RATIOS.items()
    }
    DEFAULT_RATIO = "1:1"

    def __init__(self, device="cpu"):
        try:
            self.device = comfy.model_management.intermediate_device()
        except Exception:
            self.device = device

    @classmethod
    def INPUT_TYPES(s):
        return {
            "required": {
                "ratio": (list(s.RATIOS.keys()), {"default": "1:1 (2048x2048)"}),
                "batch_size": ("INT", {"default": 1, "min": 1, "max": 4096, "step": 1}),
            }
        }

    RETURN_TYPES = ("LATENT", "INT", "INT",)
    RETURN_NAMES = ("latent", "width", "height",)
    FUNCTION = "generate"
    CATEGORY = "Salvatore Nodes/latent"

    def generate(self, ratio, batch_size=1):
        if ratio in self.RATIOS:
            width, height = self.RATIOS[ratio]
        elif ratio in self.RAW_RATIOS:
            width, height = self.RAW_RATIOS[ratio]
        else:
            clean = ratio.strip().replace(" ", "")
            matched = None
            for key, (w, h) in self.RAW_RATIOS.items():
                if clean == key or clean == f"{w}x{h}" or clean.startswith(f"{key}(") or clean.startswith(f"{key}-"):
                    matched = (w, h)
                    break
            if matched:
                width, height = matched
            else:
                width, height = self.RAW_RATIOS[self.DEFAULT_RATIO]

        adj_width = width // 8
        adj_height = height // 8
        latent = torch.zeros([batch_size, 4, adj_height, adj_width], device=self.device)
        return ({"samples": latent}, width, height)


class SalvatoreKrea2EmptyLatent:
    """Create empty latent for Krea 2 with preset aspect ratios (2MP and 1MP options)."""

    RATIOS_2MP = {
        "2MP - 1:1 (1408x1408)":   (1408, 1408),
        "2MP - 4:3 (1632x1216)":   (1632, 1216),
        "2MP - 3:2 (1728x1152)":   (1728, 1152),
        "2MP - 16:9 (1888x1056)":  (1888, 1056),
        "2MP - 2.35:1 (2176x928)": (2176, 928),
        "2MP - 4:5 (1280x1600)":   (1280, 1600),
        "2MP - 2:3 (1152x1728)":   (1152, 1728),
        "2MP - 9:16 (1056x1888)":  (1056, 1888),
    }

    RATIOS_1MP = {
        "1MP - 1:1 (1024x1024)":   (1024, 1024),
        "1MP - 4:3 (1184x896)":    (1184, 896),
        "1MP - 3:2 (1248x832)":    (1248, 832),
        "1MP - 16:9 (1376x768)":   (1376, 768),
        "1MP - 2.35:1 (1568x672)": (1568, 672),
        "1MP - 4:5 (928x1152)":    (928, 1152),
        "1MP - 2:3 (832x1248)":    (832, 1248),
        "1MP - 9:16 (768x1376)":   (768, 1376),
    }

    # Combined dictionary with 2MP ratios placed at the top
    RATIOS = {**RATIOS_2MP, **RATIOS_1MP}
    DEFAULT_RATIO = "2MP - 1:1 (1408x1408)"

    def __init__(self, device="cpu"):
        try:
            self.device = comfy.model_management.intermediate_device()
        except Exception:
            self.device = device

    @classmethod
    def INPUT_TYPES(s):
        return {
            "required": {
                "ratio": (list(s.RATIOS.keys()), {"default": s.DEFAULT_RATIO}),
                "batch_size": ("INT", {"default": 1, "min": 1, "max": 4096, "step": 1}),
            }
        }

    RETURN_TYPES = ("LATENT", "INT", "INT",)
    RETURN_NAMES = ("latent", "width", "height",)
    FUNCTION = "generate"
    CATEGORY = "Salvatore Nodes/latent"

    def generate(self, ratio, batch_size=1):
        if ratio in self.RATIOS:
            width, height = self.RATIOS[ratio]
        else:
            clean = ratio.strip()
            clean_no_spaces = clean.replace(" ", "")
            matched = None
            for key, (w, h) in self.RATIOS.items():
                ratio_part = key.split(" - ")[1].split(" ")[0] if " - " in key else key.split(" ")[0]
                dim_part = f"{w}x{h}"
                key_no_spaces = key.replace(" ", "")
                if (clean == key or clean == ratio_part or clean == dim_part
                        or clean == f"{ratio_part} ({dim_part})"
                        or clean_no_spaces in key_no_spaces):
                    matched = (w, h)
                    break
            if matched:
                width, height = matched
            else:
                width, height = self.RATIOS[self.DEFAULT_RATIO]

        adj_width = width // 8
        adj_height = height // 8
        latent = torch.zeros([batch_size, 4, adj_height, adj_width], device=self.device)
        return ({"samples": latent}, width, height)


NODE_CLASS_MAPPINGS = {
    "SalvatoreEmptyLatentImageByResolution": SalvatoreEmptyLatentImageByResolution,
    "SalvatoreEmptyLatentImageByRatio": SalvatoreEmptyLatentImageByRatio,
    "SalvatoreEmptyLatentImageByPixels": SalvatoreEmptyLatentImageByPixels,
    "SalvatoreSDXLQuickEmptyLatent": SalvatoreSDXLQuickEmptyLatent,
    "SalvatoreSDXLResolutionMultiplier": SalvatoreSDXLResolutionMultiplier,
    "SalvatoreQwen21EmptyLatent": SalvatoreQwen21EmptyLatent,
    "SalvatoreKrea2EmptyLatent": SalvatoreKrea2EmptyLatent,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "SalvatoreEmptyLatentImageByResolution": "Salvatore Empty Latent by Size",
    "SalvatoreEmptyLatentImageByRatio": "Salvatore Empty Latent by Ratio",
    "SalvatoreEmptyLatentImageByPixels": "Salvatore Empty Latent by Pixels",
    "SalvatoreSDXLQuickEmptyLatent": "Salvatore SDXL Quick Empty Latent",
    "SalvatoreSDXLResolutionMultiplier": "Salvatore SDXL Resolution Multiplier",
    "SalvatoreQwen21EmptyLatent": "Salvatore Qwen 2.1 Empty Latent",
    "SalvatoreKrea2EmptyLatent": "Salvatore Krea 2 Empty Latent",
}
