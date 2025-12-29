# CollageResearch

A Python library for creating image collages with flexible layouts, automatic image resizing, and customizable styling options.

## Features

- **Automatic Grid Layouts**: Intelligently arranges images in optimal grid patterns
- **Custom Layouts**: Full control over image positioning and sizing
- **Smart Image Resizing**: Crop-to-fit functionality preserving aspect ratios
- **Border Support**: Add colored borders to individual images
- **High Quality**: Uses LANCZOS resampling for superior image quality
- **Flexible Styling**: Customizable canvas size, spacing, and background colors

## Installation

```bash
pip install -r requirements.txt
```

## Quick Start

### Basic Usage

Create a simple grid collage:

```python
from collage_maker import create_collage

image_paths = ['photo1.jpg', 'photo2.jpg', 'photo3.jpg', 'photo4.jpg']
collage = create_collage(image_paths, 'my_collage.jpg')
```

### Custom Canvas and Styling

```python
from collage_maker import create_collage

collage = create_collage(
    image_paths,
    'styled_collage.png',
    canvas_size=(3840, 2160),  # 4K resolution
    spacing=20,
    background_color=(0, 0, 0)  # Black background
)
```

### Custom Layout

```python
from collage_maker import CollageLayout, create_collage

# Create a custom layout
layout = CollageLayout(1920, 1080, spacing=15)
layout.add_cell(0, 0, 960, 1080)      # Left half
layout.add_cell(960, 0, 960, 540)     # Top right quarter
layout.add_cell(960, 540, 960, 540)   # Bottom right quarter

# Use the custom layout
collage = create_collage(image_paths[:3], 'custom_layout.jpg', layout=layout)
```

### Adding Borders

```python
from PIL import Image
from collage_maker import apply_border

img = Image.open('photo.jpg')
bordered = apply_border(img, border_width=10, border_color=(255, 255, 255))
bordered.save('bordered_photo.jpg')
```

## API Documentation

The library is fully documented with comprehensive docstrings for all public APIs:

- **`create_collage()`** - Main function for creating collages
- **`CollageLayout`** - Layout manager for image positioning
- **`resize_image_to_fit()`** - Smart image resizing with crop-to-fit
- **`apply_border()`** - Add colored borders to images
- **`calculate_optimal_dimensions()`** - Calculate optimal grid dimensions

For detailed API documentation, see the docstrings in `collage_maker.py` or use Python's help system:

```python
import collage_maker
help(collage_maker.create_collage)
```

## Requirements

- Python 3.7+
- Pillow (PIL) 10.0.0+

## License

MIT License
