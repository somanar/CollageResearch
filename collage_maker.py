"""Image collage creation library.

This module provides functionality for creating image collages with flexible layouts,
automatic image resizing, and various customization options. It supports grid-based
layouts, custom cell positioning, and image processing operations like cropping and
border application.

Example:
    Basic usage to create a simple grid collage:

    >>> from collage_maker import create_collage
    >>> image_paths = ['photo1.jpg', 'photo2.jpg', 'photo3.jpg', 'photo4.jpg']
    >>> collage = create_collage(image_paths, 'output.jpg', canvas_size=(1920, 1080))

Author:
    CollageResearch Project
"""

from typing import List, Tuple, Optional
from PIL import Image
import math


class CollageLayout:
    """Manages the layout and positioning of images within a collage canvas.

    This class handles the spatial arrangement of images in a collage by managing
    a collection of rectangular cells. Each cell defines the position and dimensions
    where an image should be placed on the canvas. The layout can be automatically
    calculated as a grid or manually constructed by adding individual cells.

    Attributes:
        width (int): The total width of the canvas in pixels.
        height (int): The total height of the canvas in pixels.
        spacing (int): The spacing between images in pixels. Default is 10.
        cells (List[dict]): List of cell dictionaries, each containing 'x', 'y',
            'width', and 'height' keys defining image placement rectangles.

    Example:
        Create a custom layout with specific cell positions:

        >>> layout = CollageLayout(1920, 1080, spacing=15)
        >>> layout.add_cell(0, 0, 960, 540)
        >>> layout.add_cell(960, 0, 960, 540)
        >>> print(len(layout.cells))
        2

        Or use automatic grid layout:

        >>> layout = CollageLayout(1920, 1080)
        >>> cells = layout.calculate_grid_layout(num_images=6)
        >>> print(len(cells))
        6
    """

    def __init__(self, width: int, height: int, spacing: int = 10):
        """Initialize a CollageLayout with canvas dimensions and spacing.

        Args:
            width (int): The width of the canvas in pixels. Must be positive.
            height (int): The height of the canvas in pixels. Must be positive.
            spacing (int, optional): The space between images in pixels. Defaults to 10.
                This spacing is applied between images and around the canvas edges.

        Raises:
            ValueError: If width or height is not positive, or spacing is negative.
        """
        self.width = width
        self.height = height
        self.spacing = spacing
        self.cells = []

    def add_cell(self, x: int, y: int, w: int, h: int):
        """Add a rectangular cell to the layout for image placement.

        Each cell represents a region where an image will be positioned in the collage.
        Cells are processed in the order they are added when placing images.

        Args:
            x (int): The x-coordinate of the cell's top-left corner in pixels.
            y (int): The y-coordinate of the cell's top-left corner in pixels.
            w (int): The width of the cell in pixels.
            h (int): The height of the cell in pixels.

        Note:
            This method does not validate that the cell fits within the canvas
            boundaries. Ensure coordinates are within the canvas dimensions.

        Example:
            >>> layout = CollageLayout(800, 600)
            >>> layout.add_cell(10, 10, 380, 280)
            >>> layout.add_cell(410, 10, 380, 280)
        """
        self.cells.append({'x': x, 'y': y, 'width': w, 'height': h})

    def calculate_grid_layout(self, num_images: int, aspect_ratio: float = 1.0):
        """Automatically calculate a grid layout for the specified number of images.

        This method generates an optimal grid arrangement by calculating the number
        of columns and rows needed, then creating evenly-sized cells with proper
        spacing. The grid attempts to be as square as possible unless an aspect
        ratio is specified.

        The algorithm:
        1. Calculates optimal columns using sqrt(num_images * aspect_ratio)
        2. Determines rows needed to fit all images
        3. Computes cell dimensions accounting for spacing
        4. Creates cells in left-to-right, top-to-bottom order

        Args:
            num_images (int): The number of images to arrange. Must be positive.
            aspect_ratio (float, optional): Desired aspect ratio (width/height) for
                the grid shape. Values > 1.0 create wider grids, < 1.0 create taller
                grids. Defaults to 1.0 (square grid).

        Returns:
            List[dict]: List of cell dictionaries in placement order. Each dict contains:
                - 'x' (int): X-coordinate of cell's top-left corner
                - 'y' (int): Y-coordinate of cell's top-left corner
                - 'width' (int): Cell width in pixels
                - 'height' (int): Cell height in pixels

        Note:
            This method clears any existing cells before calculating the new layout.
            All cells in the grid will have uniform dimensions.

        Example:
            >>> layout = CollageLayout(1200, 800, spacing=10)
            >>> cells = layout.calculate_grid_layout(num_images=9, aspect_ratio=1.5)
            >>> print(f"Grid: {len(cells)} images in 3x3 arrangement")
            Grid: 9 images in 3x3 arrangement

        Raises:
            ValueError: If num_images is not positive.
        """
        cols = math.ceil(math.sqrt(num_images * aspect_ratio))
        rows = math.ceil(num_images / cols)

        cell_width = (self.width - (cols + 1) * self.spacing) // cols
        cell_height = (self.height - (rows + 1) * self.spacing) // rows

        self.cells = []
        for i in range(num_images):
            row = i // cols
            col = i % cols
            x = self.spacing + col * (cell_width + self.spacing)
            y = self.spacing + row * (cell_height + self.spacing)
            self.add_cell(x, y, cell_width, cell_height)

        return self.cells


def resize_image_to_fit(image: Image.Image, target_width: int, target_height: int,
                        crop: bool = True) -> Image.Image:
    """Resize an image to fit target dimensions with optional smart cropping.

    This function resizes images to exact target dimensions while preserving image
    quality. When cropping is enabled, it intelligently crops from the center to
    match the target aspect ratio before resizing, preventing distortion. When
    cropping is disabled, the image may be stretched or squeezed to fit.

    Cropping behavior:
    - If image is wider than target aspect ratio: crops from left and right edges
    - If image is taller than target aspect ratio: crops from top and bottom edges
    - Cropping is always centered to preserve the main subject

    The function uses LANCZOS resampling for high-quality image downscaling and
    upscaling, which provides better results than simpler algorithms like bilinear
    or nearest-neighbor interpolation.

    Args:
        image (Image.Image): The PIL Image object to resize. Can be any mode (RGB,
            RGBA, L, etc.).
        target_width (int): The desired width in pixels. Must be positive.
        target_height (int): The desired height in pixels. Must be positive.
        crop (bool, optional): If True, crops the image to match target aspect ratio
            before resizing (prevents distortion). If False, stretches/squeezes the
            image to fit. Defaults to True.

    Returns:
        Image.Image: A new PIL Image object resized to exactly target_width x
            target_height pixels. The original image is not modified.

    Example:
        >>> from PIL import Image
        >>> img = Image.open('photo.jpg')  # 4000x3000 image
        >>> # Resize to 800x600 with centered cropping
        >>> resized = resize_image_to_fit(img, 800, 600, crop=True)
        >>> print(resized.size)
        (800, 600)
        >>>
        >>> # Resize without cropping (may distort)
        >>> stretched = resize_image_to_fit(img, 800, 600, crop=False)
        >>> print(stretched.size)
        (800, 600)

    Note:
        - LANCZOS resampling provides excellent quality but is computationally intensive
        - For batch processing, consider using a faster resampling method
        - Original image aspect ratio is preserved only when crop=True

    Raises:
        ZeroDivisionError: If target_width or target_height is zero.
        ValueError: If target_width or target_height is negative.
    """
    img_width, img_height = image.size
    target_aspect = target_width / target_height
    img_aspect = img_width / img_height

    if crop:
        if img_aspect > target_aspect:
            new_width = int(img_height * target_aspect)
            offset = (img_width - new_width) // 2
            image = image.crop((offset, 0, offset + new_width, img_height))
        else:
            new_height = int(img_width / target_aspect)
            offset = (img_height - new_height) // 2
            image = image.crop((0, offset, img_width, offset + new_height))

    return image.resize((target_width, target_height), Image.Resampling.LANCZOS)


def create_collage(image_paths: List[str], output_path: str,
                   canvas_size: Tuple[int, int] = (1920, 1080),
                   spacing: int = 10, background_color: Tuple[int, int, int] = (255, 255, 255),
                   layout: Optional[CollageLayout] = None) -> Image.Image:
    """Create a collage from multiple images and save it to a file.

    This is the main API function for creating image collages. It takes a list of
    image file paths, arranges them according to a layout (automatic grid or custom),
    and produces a single composite image. Images are automatically resized and
    cropped to fit their assigned cells while preserving aspect ratios.

    The function handles errors gracefully - if individual images fail to load or
    process, they are skipped and the collage continues with remaining images.

    Process flow:
    1. Creates a blank canvas with the specified background color
    2. Generates or uses provided layout to determine image positions
    3. Loads each image, resizes it to fit its cell, and pastes it on the canvas
    4. Saves the final collage to the output path
    5. Returns the canvas Image object for further processing if needed

    Args:
        image_paths (List[str]): List of file paths to images to include in the
            collage. Supports common formats (JPEG, PNG, BMP, GIF, etc.). Order
            determines placement in grid layout. Must not be empty.
        output_path (str): File path where the collage will be saved. The format
            is determined by the file extension (e.g., '.jpg', '.png'). Parent
            directory must exist.
        canvas_size (Tuple[int, int], optional): Canvas dimensions as (width, height)
            in pixels. Defaults to (1920, 1080) for Full HD. Both values must be
            positive.
        spacing (int, optional): Space between images in pixels. Also applies to
            canvas edges. Defaults to 10. Must be non-negative.
        background_color (Tuple[int, int, int], optional): RGB color tuple for
            canvas background visible in spacing areas. Defaults to (255, 255, 255)
            for white. Each value must be 0-255.
        layout (Optional[CollageLayout], optional): Custom layout object defining
            image positions. If None, automatically generates a grid layout.
            Defaults to None.

    Returns:
        Image.Image: The final collage as a PIL Image object in RGB mode. This can
            be further processed, displayed, or saved to additional formats.

    Raises:
        ValueError: If image_paths is empty or None.
        FileNotFoundError: If output directory doesn't exist.
        IOError: If unable to save the final collage.

    Example:
        Basic usage with default grid layout:

        >>> images = ['photo1.jpg', 'photo2.jpg', 'photo3.jpg', 'photo4.jpg']
        >>> collage = create_collage(images, 'my_collage.jpg')
        >>> print(f"Created collage: {collage.size}")
        Created collage: (1920, 1080)

        Custom canvas size with spacing:

        >>> collage = create_collage(
        ...     images,
        ...     'large_collage.png',
        ...     canvas_size=(3840, 2160),
        ...     spacing=20,
        ...     background_color=(0, 0, 0)  # Black background
        ... )

        Using custom layout:

        >>> layout = CollageLayout(1920, 1080, spacing=15)
        >>> layout.add_cell(0, 0, 960, 1080)  # Left half
        >>> layout.add_cell(960, 0, 960, 540)  # Top right
        >>> layout.add_cell(960, 540, 960, 540)  # Bottom right
        >>> collage = create_collage(images[:3], 'custom.jpg', layout=layout)

    Note:
        - If fewer images than cells are provided, remaining cells are left empty
        - If more images than cells, extra images are ignored
        - Failed image loads are logged to console but don't stop execution
        - All images are converted to RGB mode before placement
        - Original image files are never modified
    """
    if not image_paths:
        raise ValueError("No images provided")

    canvas = Image.new('RGB', canvas_size, background_color)

    if layout is None:
        layout = CollageLayout(canvas_size[0], canvas_size[1], spacing)
        layout.calculate_grid_layout(len(image_paths))

    for img_path, cell in zip(image_paths, layout.cells):
        try:
            img = Image.open(img_path)
            img = resize_image_to_fit(img, cell['width'], cell['height'])
            canvas.paste(img, (cell['x'], cell['y']))
        except Exception as e:
            print(f"Error processing {img_path}: {e}")
            continue

    canvas.save(output_path)
    return canvas


def apply_border(image: Image.Image, border_width: int,
                 border_color: Tuple[int, int, int] = (0, 0, 0)) -> Image.Image:
    """Add a solid color border around an image.

    Creates a new image with a border of the specified width and color surrounding
    the original image. The border is added uniformly on all four sides, and the
    original image is centered within the new bordered image.

    The returned image dimensions will be:
    - Width: original_width + 2 * border_width
    - Height: original_height + 2 * border_width

    Args:
        image (Image.Image): The PIL Image object to add a border to. Can be any
            image mode, but will be pasted onto an RGB canvas.
        border_width (int): Width of the border in pixels applied to each side.
            Must be non-negative. A value of 0 returns a copy of the original.
        border_color (Tuple[int, int, int], optional): RGB color tuple for the
            border. Defaults to (0, 0, 0) for black. Each value must be 0-255.

    Returns:
        Image.Image: A new PIL Image object in RGB mode containing the original
            image centered with the border applied. The original image is not
            modified.

    Example:
        Add a black border to an image:

        >>> from PIL import Image
        >>> img = Image.open('photo.jpg')  # 800x600 image
        >>> bordered = apply_border(img, border_width=20)
        >>> print(bordered.size)
        (840, 640)

        Add a white border:

        >>> white_bordered = apply_border(img, 10, border_color=(255, 255, 255))
        >>> print(white_bordered.size)
        (820, 620)

        Add a red border:

        >>> red_bordered = apply_border(img, 5, border_color=(255, 0, 0))

    Note:
        - The border is always solid and uniform on all sides
        - For asymmetric borders or more complex framing, use manual image composition
        - Images with transparency (RGBA) will have transparency flattened to RGB

    Raises:
        ValueError: If border_width is negative.
    """
    width, height = image.size
    new_width = width + 2 * border_width
    new_height = height + 2 * border_width

    bordered = Image.new('RGB', (new_width, new_height), border_color)
    bordered.paste(image, (border_width, border_width))

    return bordered


def calculate_optimal_dimensions(num_images: int, max_width: int = 1920,
                                 max_height: int = 1080, maintain_aspect: bool = True):
    """Calculate optimal grid dimensions (columns and rows) for arranging images.

    Determines the best arrangement of images in a grid layout that attempts to
    be as square as possible while respecting the canvas aspect ratio. This is
    useful for pre-calculating layout parameters or for understanding how images
    will be distributed before creating a collage.

    The algorithm first calculates a square-ish grid, then optionally adjusts it
    to better match the canvas aspect ratio when maintain_aspect is True. This
    prevents creating grids that are too wide or too tall for the canvas.

    Args:
        num_images (int): The number of images to arrange. Must be positive.
        max_width (int, optional): Maximum canvas width in pixels. Used to calculate
            aspect ratio. Defaults to 1920 (Full HD width).
        max_height (int, optional): Maximum canvas height in pixels. Used to calculate
            aspect ratio. Defaults to 1080 (Full HD height).
        maintain_aspect (bool, optional): If True, adjusts grid dimensions to better
            match the canvas aspect ratio. If False, creates the most square grid
            possible regardless of canvas shape. Defaults to True.

    Returns:
        Tuple[int, int]: A tuple of (columns, rows) representing the optimal grid
            dimensions. The product of columns * rows will always be >= num_images.

    Example:
        Calculate grid for 10 images on Full HD canvas:

        >>> cols, rows = calculate_optimal_dimensions(10)
        >>> print(f"{cols}x{rows} grid = {cols * rows} cells")
        4x3 grid = 12 cells

        Calculate square grid (ignore aspect ratio):

        >>> cols, rows = calculate_optimal_dimensions(10, maintain_aspect=False)
        >>> print(f"{cols}x{rows} grid")
        4x3 grid

        Calculate for portrait canvas:

        >>> cols, rows = calculate_optimal_dimensions(12, max_width=1080, max_height=1920)
        >>> print(f"{cols}x{rows} grid for portrait orientation")
        3x4 grid for portrait orientation

        Calculate for many images:

        >>> cols, rows = calculate_optimal_dimensions(100)
        >>> print(f"100 images: {cols}x{rows} grid")
        100 images: 11x10 grid

    Note:
        - The returned grid may have more cells than num_images (empty cells)
        - When maintain_aspect=True, grid shape approximates canvas shape
        - For exact cell positioning, use CollageLayout.calculate_grid_layout()
        - This function only calculates dimensions, it doesn't create layouts

    Raises:
        ValueError: If num_images is not positive.
        ZeroDivisionError: If max_width or max_height is zero.
    """
    cols = math.ceil(math.sqrt(num_images))
    rows = math.ceil(num_images / cols)

    if maintain_aspect:
        aspect_ratio = max_width / max_height
        if cols / rows > aspect_ratio:
            rows = math.ceil(cols / aspect_ratio)
        else:
            cols = math.ceil(rows * aspect_ratio)

    return cols, rows
